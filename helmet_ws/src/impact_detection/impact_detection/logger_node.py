"""black_box_logger node: keeps a rolling buffer of every configured topic and, for each final
impact event, writes a crash log folder (see blackbox.py).

Topic types are discovered at runtime from the ROS graph, so teammates' topics are recorded
whatever message types they end up using; topics that appear later are picked up automatically.
Teammates' data closest to the impact is copied into summary.json under context.team.
"""
from __future__ import annotations

import json
import os
import time
from collections import deque
from pathlib import Path

import rclpy
from rclpy.clock import Clock, ClockType
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from rosidl_runtime_py.utilities import get_message
from std_msgs.msg import String

from .blackbox import summarize_impact_estimator, write_crash_log
from .ros_util import msg_time, msg_to_dict, rows_from_messages, spin

DEFAULT_TOPICS = [
    "/imu/data_raw", "/imu/high_g", "/imu/mag", "/fsr/array",
    "/ekf/orientation", "/ekf/linear_accel", "/ekf/accel_gated",
    "/impact/location", "/impact/force", "/head_motion/metrics",
    "/helmet/impacts", "/helmet/severity",   # Maggie's helmet_impact estimator
]  # add "/ground_truth/state" to also keep truth in each crash log (simulation only)
TEAM_TOPICS = ["/ekf/orientation", "/ekf/linear_accel", "/impact/location", "/impact/force",
               "/head_motion/metrics"]
# published only when the value changes (std_msgs/Bool, no header: stamped on receipt). Never
# waited for before writing, and each log also keeps the last value before the window starts.
STATE_TOPICS = ["/ekf/accel_gated"]


class BlackBoxLogger(Node):
    def __init__(self):
        super().__init__("black_box_logger")
        p = self.declare_parameter
        self.topics = list(p("topics", DEFAULT_TOPICS).value)
        self.team_topics = list(p("team_topics", TEAM_TOPICS).value)
        self.state_topics = set(p("state_topics", STATE_TOPICS).value)
        self.out_dir = Path(os.path.expanduser(p("output_dir", "~/helmet_logs").value))
        self.buffer_s = float(p("buffer_s", 16.0).value)  # >= pre + max_event + post
        self.settle_s = float(p("settle_s", 1.0).value)
        # slower nodes (e.g. helmet_impact) can run behind real time: before writing, wait until
        # every continuously publishing topic has data up to the window end, at most this long
        self.max_wait_s = float(p("max_wait_s", 15.0).value)
        self.stall_s = float(p("stall_s", 3.0).value)   # wall s without /clock moving = sim stopped
        self._last_sim, self._last_sim_wall = None, time.monotonic()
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
        # wall-clock timer: a sim-time timer stops with /clock, and then nothing pending is written
        self.create_timer(0.1, self._flush_pending, clock=Clock(clock_type=ClockType.STEADY_TIME))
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

    def _lagging(self, t_needed: float) -> list:
        """Continuous topics (>= 5 msgs buffered) whose newest sample is still before t_needed."""
        return [tp for tp, d in self.buf.items()
                if tp not in self.state_topics and len(d) >= 5 and d[-1][0] < t_needed]

    def _flush_pending(self, force: bool = False):
        """Write each pending event once it has settled and every topic has caught up, or after
        max_wait_s. When the simulator finishes, /clock stops and a wait in sim time would never
        end (the log was then never written): if sim time hasn't moved for stall_s of wall time,
        the waits end. On shutdown (force) everything pending is written."""
        now, wall = self._now(), time.monotonic()
        if now != self._last_sim:
            self._last_sim, self._last_sim_wall = now, wall
        stalled = force or wall - self._last_sim_wall > self.stall_s
        ready, keep = [], []
        for item in self.pending:
            due, ev = item
            if due > now and not stalled:
                keep.append(item)
                continue
            lag = self._lagging(ev["window_end"])
            if lag and now < due + self.max_wait_s and not stalled:
                keep.append(item)
                continue
            ev["_incomplete_topics"] = lag
            ready.append(ev)
        self.pending = keep
        for ev in ready:
            lag = ev.pop("_incomplete_topics")
            if lag:
                self.get_logger().warn(f"event {ev['event_id']}: writing without waiting longer; "
                                       f"still behind: {', '.join(lag)}")
            try:
                self._write(ev, lag)
            except Exception as exc:  # never let one bad event kill the black box
                self.get_logger().error(f"failed to write event {ev.get('event_id')}: {exc!r}")

    def _estimator_summary(self, ev, labels):
        imp, sev = self.buf.get("/helmet/impacts"), self.buf.get("/helmet/severity")
        if not imp and not sev:
            return None
        lo = ev["t_onset"] - 0.05
        hi = max(h["t_end"] for h in ev["hits"]) + 0.3
        try:
            impacts = [(t, _impacts_of(m)) for t, m in (imp or []) if lo <= t <= hi and len(m.impacts)]
            severities = [(t, _severity_of(m)) for t, m in (sev or []) if lo <= t <= hi]
        except AttributeError as exc:  # message layout changed: keep the raw CSVs, skip the summary
            self.get_logger().warn(f"cannot read helmet_impact messages ({exc}); summary skipped")
            return None
        per_hit = []
        locs, forces = self.buf.get("/impact/location"), self.buf.get("/impact/force")
        if locs:
            fmap = {round(t, 6): m for t, m in (forces or [])}
            for t, m in locs:
                if lo <= t <= hi and hasattr(m, "point"):
                    fm = fmap.get(round(t, 6))
                    f = float(fm.vector.x) if fm is not None and hasattr(fm, "vector") else float("nan")
                    per_hit.append((t, [m.point.x, m.point.y, m.point.z], f))
        return summarize_impact_estimator(ev, impacts, severities, labels, per_hit=per_hit)

    def _write(self, ev, incomplete=()):
        t0, t1 = ev["window_start"], ev["window_end"]
        streams = {}
        for topic, d in self.buf.items():
            if topic == "/helmet/impacts":  # handled below (impact rows only)
                continue
            items = [(t, msg) for t, msg in d if t0 <= t <= t1]
            if topic in self.state_topics:  # also the value in force when the window starts
                before = [(t, msg) for t, msg in d if t < t0]
                items = before[-1:] + items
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
        if incomplete:
            ctx["incomplete_topics"] = list(incomplete)
        loc = (team.get("/impact/location") or {}).get("value", {}).get("point")
        if loc and ev.get("location_estimate"):
            import math
            a = [loc["x"], loc["y"], loc["z"]]
            b = ev["location_estimate"]
            na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
            if na > 0 and nb > 0:
                c = max(-1.0, min(1.0, sum(x * y for x, y in zip(a, b)) / (na * nb)))
                ctx["imu_vs_fsr_location_deg"] = math.degrees(math.acos(c))
        labels = (self.sim_info.get("labels") or {}).get("labels", []) if self.sim_info else []
        est = self._estimator_summary(ev, labels)
        if est:
            ctx["impact_estimator"] = est
        if self.sim_info:
            ctx["simulation"] = {
                "scenario": (self.sim_info.get("scenario") or {}).get("scenario", {}).get("name"),
                "seed": (self.sim_info.get("scenario") or {}).get("scenario", {}).get("seed"),
                "labels_in_window": [L for L in labels if t0 <= L.get("t_onset_abs", -1) <= t1],
            }
        # Maggie's per-sample arrays are mostly empty: keep the rows with an impact only
        if "/helmet/impacts" in self.buf:
            items = [(t, m) for t, m in self.buf["/helmet/impacts"] if t0 <= t <= t1 and len(m.impacts)]
            if items:
                streams["/helmet/impacts"] = rows_from_messages(items)
            else:
                streams.pop("/helmet/impacts", None)
        path = write_crash_log(self.out_dir, ev, streams, ctx, self.make_plot, self.max_events)
        self.p_saved.publish(String(data=str(path)))
        self.get_logger().info(f"crash log written: {path} ({sum(len(r) for _, r in streams.values())} samples)")


def _impacts_of(msg) -> list:
    out = []
    for i in getattr(msg, "impacts", []):
        p = i.location
        out.append(dict(location=[p.x, p.y, p.z], magnitude_n=float(i.magnitude_n),
                        normal_n=float(i.normal_n), tangential_n=float(i.tangential_n),
                        peak_pressure_kpa=float(i.peak_pressure_kpa), n_sensors=len(i.sensor_ids)))
    return out


def _severity_of(msg) -> dict:
    return {k: float(getattr(msg, k, 0.0)) for k in
            ("peak_linear_g", "hic15", "severity_index", "bric", "icp_coup_kpa", "severity_class")}


def main(args=None):
    rclpy.init(args=args)
    node = BlackBoxLogger()
    try:
        spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        try:
            node._flush_pending(force=True)   # never lose a pending crash log on shutdown
        except Exception as exc:  # noqa: BLE001
            node.get_logger().error(f"flush on shutdown failed: {exc!r}")
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
