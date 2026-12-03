"""black_box_logger node: keeps a rolling buffer of every configured topic and, for each final
impact event, writes a crash log folder (see blackbox.py).

Topic types are discovered at runtime from the ROS graph, so teammates' topics are recorded
whatever message types they end up using; topics that appear later are picked up automatically.
Teammates' data closest to the impact is copied into summary.json under context.team.
"""
from __future__ import annotations

import json
import os
from collections import deque
from pathlib import Path

import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from rosidl_runtime_py.utilities import get_message
from std_msgs.msg import String

from .blackbox import write_crash_log
from .ros_util import msg_time, msg_to_dict, rows_from_messages, spin

DEFAULT_TOPICS = [
    "/imu/data_raw", "/imu/high_g", "/imu/mag", "/fsr/array",
    "/ekf/orientation", "/ekf/linear_accel",
    "/impact/location", "/impact/force", "/head_motion/metrics",
]  # add "/ground_truth/state" to also keep truth in each crash log (simulation only)
TEAM_TOPICS = ["/ekf/orientation", "/ekf/linear_accel", "/impact/location", "/impact/force",
               "/head_motion/metrics"]


class BlackBoxLogger(Node):
    def __init__(self):
        super().__init__("black_box_logger")
        p = self.declare_parameter
        self.topics = list(p("topics", DEFAULT_TOPICS).value)
        self.team_topics = list(p("team_topics", TEAM_TOPICS).value)
        self.out_dir = Path(os.path.expanduser(p("output_dir", "~/helmet_logs").value))
        self.buffer_s = float(p("buffer_s", 16.0).value)  # >= pre + max_event + post
        self.settle_s = float(p("settle_s", 1.0).value)
        self.make_plot = bool(p("make_plot", True).value)
        self.max_events = int(p("max_events", 200).value)
        self.log_rejected = bool(p("log_rejected", True).value)
        self.buf: dict[str, deque] = {}
        self.subs = {}
        self.pending = []
        self.sim_info = {}
        self.out_dir.mkdir(parents=True, exist_ok=True)

        self.create_subscription(String, "/impact/event_json", self._event, 50)
        latched = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE,
                             durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.create_subscription(String, "/sim/scenario", lambda m: self._sim("scenario", m), latched)
        self.create_subscription(String, "/sim/labels_json", lambda m: self._sim("labels", m), latched)
        self.p_saved = self.create_publisher(String, "/blackbox/saved", 10)
        self.create_timer(1.0, self._discover)
        self.create_timer(0.1, self._flush_pending)
        self._discover()
        self.get_logger().info(f"black box logging to {self.out_dir}")

    # ---------------------------------------------------------------- recording
    def _discover(self):
        types = dict(self.get_topic_names_and_types())
        for topic in self.topics:
            if topic in self.subs or topic not in types:
                continue
            try:
                cls = get_message(types[topic][0])
            except Exception as exc:
                self.get_logger().warn(f"cannot import type for {topic}: {exc}")
                continue
            self.buf[topic] = deque()
            qos = QoSProfile(depth=5000, reliability=ReliabilityPolicy.RELIABLE)
            self.subs[topic] = self.create_subscription(cls, topic, lambda m, tp=topic: self._store(tp, m), qos)
            self.get_logger().info(f"recording {topic} [{types[topic][0]}]")

    def _now(self) -> float:
        return self.get_clock().now().nanoseconds * 1e-9

    def _store(self, topic, msg):
        t = msg_time(msg, self._now())
        d = self.buf[topic]
        d.append((t, msg))
        while d and d[0][0] < t - self.buffer_s:
            d.popleft()

    def _sim(self, key, m):
        try:
            self.sim_info[key] = json.loads(m.data)
        except json.JSONDecodeError:
            pass

    # ---------------------------------------------------------------- events
    def _event(self, m: String):
        ev = json.loads(m.data)
        if ev.get("stage") != "final":
            return
        if ev.get("rejected") and not self.log_rejected:
            return
        self.pending.append((self._now() + self.settle_s, ev))

    def _flush_pending(self):
        now = self._now()
        ready = [e for due, e in self.pending if due <= now]
        self.pending = [(due, e) for due, e in self.pending if due > now]
        for ev in ready:
            try:
                self._write(ev)
            except Exception as exc:  # never let one bad event kill the black box
                self.get_logger().error(f"failed to write event {ev.get('event_id')}: {exc!r}")

    def _write(self, ev):
        t0, t1 = ev["window_start"], ev["window_end"]
        streams = {}
        for topic, d in self.buf.items():
            items = [(t, msg) for t, msg in d if t0 <= t <= t1]
            if items:
                streams[topic] = rows_from_messages(items)
        team = {}
        for topic in self.team_topics:
            d = self.buf.get(topic)
            if not d:
                continue
            # teammates' post-impact summaries may arrive after the window closes: accept until now
            cand = [(t, msg) for t, msg in d if t0 <= t <= max(t1, self._now())]
            if not cand:
                continue
            if topic == "/head_motion/metrics":   # post-impact summary: latest one
                t, msg = cand[-1]
            else:                                  # value closest to impact onset
                t, msg = min(cand, key=lambda x: abs(x[0] - ev["t_onset"]))
            team[topic] = {"t": t, "dt_from_onset": t - ev["t_onset"], "value": msg_to_dict(msg)}
        ctx = {"team": team}
        loc = (team.get("/impact/location") or {}).get("value", {}).get("point")
        if loc and ev.get("location_estimate"):
            import math
            a = [loc["x"], loc["y"], loc["z"]]
            b = ev["location_estimate"]
            na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
            if na > 0 and nb > 0:
                c = max(-1.0, min(1.0, sum(x * y for x, y in zip(a, b)) / (na * nb)))
                ctx["imu_vs_fsr_location_deg"] = math.degrees(math.acos(c))
        if self.sim_info:
            labels = (self.sim_info.get("labels") or {}).get("labels", [])
            ctx["simulation"] = {
                "scenario": (self.sim_info.get("scenario") or {}).get("scenario", {}).get("name"),
                "seed": (self.sim_info.get("scenario") or {}).get("scenario", {}).get("seed"),
                "labels_in_window": [L for L in labels if t0 <= L.get("t_onset_abs", -1) <= t1],
            }
        path = write_crash_log(self.out_dir, ev, streams, ctx, self.make_plot, self.max_events)
        self.p_saved.publish(String(data=str(path)))
        self.get_logger().info(f"crash log written: {path} ({sum(len(r) for _, r in streams.values())} samples)")


def main(args=None):
    rclpy.init(args=args)
    node = BlackBoxLogger()
    try:
        spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
