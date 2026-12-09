"""PLACEHOLDER teammate nodes so the full pipeline (and the black-box logger's team section) can
be exercised before the real EKF / localization / dead-reckoning nodes exist. They cheat with
ground truth where convenient. Replace with Mack's, Maggie's and Mike's nodes; message types
here are only the proposals in docs/INTERFACES.md.

  ekf stub            /ekf/orientation (QuaternionStamped), /ekf/linear_accel (Vector3Stamped, m/s^2,
                      head frame, gravity removed) -- ground truth + noise, at ekf_rate_hz
  localization stub   /impact/location (PointStamped, unit vector, head frame),
                      /impact/force (Vector3Stamped, N, x = magnitude) -- FSR weighted centroid
  dead-reckoning stub /head_motion/metrics (std_msgs/String JSON) -- truth displacement/rotation
                      over the 2 s after each final impact event, in the agreed format (see
                      docs/INTERFACES.md); off when Mike's helmet_dead_reckoning node runs
"""
from __future__ import annotations

import json
import math
from collections import deque

import numpy as np
import rclpy

from impact_detection.ros_util import spin
from geometry_msgs.msg import PointStamped, QuaternionStamped, Vector3Stamped
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from std_msgs.msg import String

from helmet_msgs.msg import FsrArray, FsrLayout, GroundTruth


def _sec(stamp):
    return stamp.sec + stamp.nanosec * 1e-9


def _angle_deg(q0, q1):
    """Rotation angle between two unit quaternions, degrees (0..180)."""
    dot = abs(q0.w * q1.w + q0.x * q1.x + q0.y * q1.y + q0.z * q1.z)
    return math.degrees(2 * math.acos(min(1.0, dot)))


class TeamStubs(Node):
    def __init__(self):
        super().__init__("team_stubs")
        p = self.declare_parameter
        self.en_ekf = p("enable_ekf", True).value
        self.en_loc = p("enable_localization", True).value
        self.en_dr = p("enable_dead_reckoning", True).value
        self.ekf_stride = max(1, int(round(1000.0 / float(p("ekf_rate_hz", 100.0).value))))
        self.contact_n = float(p("contact_threshold_n", 50.0).value)
        self.rng = np.random.default_rng(0)
        qos = QoSProfile(depth=5000, reliability=ReliabilityPolicy.RELIABLE)
        latched = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.gt = deque(maxlen=20000)
        self.k = 0
        self.create_subscription(GroundTruth, "/ground_truth/state", self._gt, qos)
        if self.en_ekf:
            self.p_ori = self.create_publisher(QuaternionStamped, "/ekf/orientation", qos)
            self.p_lin = self.create_publisher(Vector3Stamped, "/ekf/linear_accel", qos)
        if self.en_loc:
            self.layout = None
            self.base = None
            self.burst = None
            self.create_subscription(FsrLayout, "/fsr/layout", self._layout, latched)
            self.create_subscription(FsrArray, "/fsr/array", self._fsr, qos)
            self.p_loc = self.create_publisher(PointStamped, "/impact/location", 10)
            self.p_force = self.create_publisher(Vector3Stamped, "/impact/force", 10)
        if self.en_dr:
            self.pending = []
            self.create_subscription(String, "/impact/event_json", self._event, 10)
            self.p_dr = self.create_publisher(String, "/head_motion/metrics", 10)
        parts = [n for n, on in (("ekf", self.en_ekf), ("localization", self.en_loc),
                                 ("dead_reckoning", self.en_dr)) if on]
        if parts:
            self.get_logger().warn(f"team_stubs running: PLACEHOLDER data (ground-truth based) for "
                                   f"{', '.join(parts)}, not the real team nodes")
        else:
            self.get_logger().info("team_stubs: every real team node is running, no stub output")

    # ---- ekf stub
    def _gt(self, m: GroundTruth):
        self.gt.append(m)
        self.k += 1
        if self.en_ekf and self.k % self.ekf_stride == 0:
            q = QuaternionStamped()
            q.header = m.header
            q.header.frame_id = "world"
            n = self.rng.normal(0, 0.005, 3)
            qq = np.array([m.orientation.w, m.orientation.x + n[0], m.orientation.y + n[1], m.orientation.z + n[2]])
            qq /= np.linalg.norm(qq)
            q.quaternion.w, q.quaternion.x, q.quaternion.y, q.quaternion.z = map(float, qq)
            self.p_ori.publish(q)
            v = Vector3Stamped()
            v.header = m.header
            v.header.frame_id = "head"
            a = m.linear_accel_body
            e = self.rng.normal(0, 0.05, 3)
            v.vector.x, v.vector.y, v.vector.z = a.x + e[0], a.y + e[1], a.z + e[2]
            self.p_lin.publish(v)
        if self.en_dr and self.pending:
            self._check_dr(_sec(m.header.stamp))

    # ---- localization stub
    def _layout(self, m: FsrLayout):
        self.layout = np.array([[p.x, p.y, p.z] for p in m.position])

    def _fsr(self, m: FsrArray):
        if self.layout is None:
            return
        f = np.asarray(m.force, dtype=float)
        if self.base is None:
            self.base = f.copy()
        excess = np.clip(f - self.base, 0, None)
        total = float(excess.sum())
        t = _sec(m.header.stamp)
        if total > self.contact_n:
            if self.burst is None or total > self.burst[1]:
                self.burst = (t, total, excess, m.header)
        else:
            self.base = 0.99 * self.base + 0.01 * f
            if self.burst is not None and t - self.burst[0] > 0.02:
                t0, tot, ex, hdr = self.burst
                c = (ex[:, None] * self.layout).sum(0)
                c /= (np.linalg.norm(c) or 1.0)
                pt = PointStamped()
                pt.header = hdr
                pt.point.x, pt.point.y, pt.point.z = map(float, c)
                self.p_loc.publish(pt)
                fv = Vector3Stamped()
                fv.header = hdr
                fv.vector.x = tot
                self.p_force.publish(fv)
                az, el = math.degrees(math.atan2(c[1], c[0])), math.degrees(math.asin(max(-1, min(1, c[2]))))
                self.get_logger().info(f"[stub] impact location az {az:.0f} deg el {el:.0f} deg, force {tot:.0f} N")
                self.burst = None

    # ---- dead-reckoning stub
    def _event(self, m: String):
        ev = json.loads(m.data)
        if ev.get("stage") == "final" and not ev.get("rejected"):
            self.pending.append(ev)

    def _check_dr(self, now):
        for ev in list(self.pending):
            t0, t1 = ev["t_onset"], ev["t_onset"] + 2.0
            if now < t1:
                continue
            self.pending.remove(ev)
            seg = [g for g in self.gt if t0 - 0.01 <= _sec(g.header.stamp) <= t1]
            if len(seg) < 2:
                continue
            p0, p1 = seg[0].position, seg[-1].position
            q0, q1 = seg[0].orientation, seg[-1].orientation
            total = sum(_angle_deg(a.orientation, b.orientation) for a, b in zip(seg, seg[1:]))
            out = dict(event_id=ev["event_id"], window_s=[t0, t1],
                       displacement_m=[p1.x - p0.x, p1.y - p0.y, p1.z - p0.z],
                       net_rotation_deg=_angle_deg(q0, q1),      # start -> end orientation
                       total_rotation_deg=total,                 # all turning along the way
                       final_orientation=[q1.w, q1.x, q1.y, q1.z],  # world <- head, w x y z
                       peak_speed_mps=max(math.sqrt(g.velocity.x ** 2 + g.velocity.y ** 2 + g.velocity.z ** 2) for g in seg),
                       source="team_stubs (ground truth placeholder)")
            self.p_dr.publish(String(data=json.dumps(out)))


def main(args=None):
    rclpy.init(args=args)
    node = TeamStubs()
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
