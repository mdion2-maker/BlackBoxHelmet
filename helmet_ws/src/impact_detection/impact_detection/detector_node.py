"""impact_detector node: thin ROS wrapper around detector.ImpactDetector.

Subscribes /imu/data_raw, /imu/high_g, /fsr/array (and optionally /ekf/linear_accel).
Publishes  /impact/trigger     ImpactEvent, stage PRELIMINARY (~50 ms after the first pulse)
           /impact/event       ImpactEvent, stage FINAL (after the 2 s post window)
           /impact/event_json  std_msgs/String, both stages, full detail incl. per-hit metrics
Every DetectorConfig field is a ROS parameter (severity thresholds as severity.<name>).
All timing uses message header stamps, never arrival time.
"""
from __future__ import annotations

import dataclasses

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import Imu
from std_msgs.msg import String

from helmet_msgs.msg import FsrArray, ImpactEvent

from .detector import DetectorConfig, ImpactDetector
from .ros_util import event_to_msg, stamp_to_sec, to_json, spin
from .severity import SeverityThresholds


class DetectorNode(Node):
    def __init__(self):
        super().__init__("impact_detector")
        cfg = {}
        for f in dataclasses.fields(DetectorConfig):
            if f.name == "severity":
                continue
            default = f.default
            if isinstance(default, tuple):
                default = [float(x) for x in default]
            cfg[f.name] = self.declare_parameter(f.name, default).value
        sev = {f.name: self.declare_parameter(f"severity.{f.name}", f.default).value
               for f in dataclasses.fields(SeverityThresholds)}
        cfg["severity"] = sev
        self.cfg = DetectorConfig.from_dict(cfg)
        self.det = ImpactDetector(self.cfg)
        self.frame = self.declare_parameter("frame_id", "head").value
        use_ekf = self.declare_parameter("use_ekf_linear_accel", False).value

        qos = QoSProfile(depth=5000, reliability=ReliabilityPolicy.RELIABLE)
        self.create_subscription(Imu, "/imu/data_raw", self._imu, qos)
        self.create_subscription(Imu, "/imu/high_g", self._hg, qos)
        self.create_subscription(FsrArray, "/fsr/array", self._fsr, qos)
        if use_ekf:
            from geometry_msgs.msg import Vector3Stamped
            self.create_subscription(Vector3Stamped, "/ekf/linear_accel", self._ekf, qos)
        self.p_trig = self.create_publisher(ImpactEvent, "/impact/trigger", 10)
        self.p_event = self.create_publisher(ImpactEvent, "/impact/event", 10)
        self.p_json = self.create_publisher(String, "/impact/event_json", 10)
        self.n_imu = 0
        self.last_stamp = None
        self.get_logger().info(
            f"impact detector up: floor {self.cfg.floor_g} g, k {self.cfg.k_sigma}, "
            f"window -{self.cfg.pre_s}/+{self.cfg.post_s} s, pulse {self.cfg.min_pulse_ms}-{self.cfg.max_pulse_ms} ms")

    def _imu(self, m: Imu):
        t = stamp_to_sec(m.header.stamp)
        if self.last_stamp is not None and t <= self.last_stamp:
            if t < self.last_stamp - 1.0:  # bag looped / sim restarted
                self.get_logger().warn("time jumped backwards; resetting detector")
                self.det = ImpactDetector(self.cfg)
            else:
                return  # duplicate / out of order sample
        self.last_stamp = t
        a, w = m.linear_acceleration, m.angular_velocity
        for ev in self.det.on_imu(t, (a.x, a.y, a.z), (w.x, w.y, w.z)):
            self._publish(ev)

    def _hg(self, m: Imu):
        a = m.linear_acceleration
        self.det.on_high_g(stamp_to_sec(m.header.stamp), (a.x, a.y, a.z))

    def _fsr(self, m: FsrArray):
        self.det.on_fsr(stamp_to_sec(m.header.stamp), m.force)

    def _ekf(self, m):
        v = m.vector
        self.det.on_ekf_linear_accel(stamp_to_sec(m.header.stamp), (v.x, v.y, v.z))

    def _publish(self, ev: dict):
        msg = event_to_msg(ev, self.frame)
        (self.p_event if ev["stage"] == "final" else self.p_trig).publish(msg)
        self.p_json.publish(String(data=to_json(ev)))
        status = ("REJECTED " + ",".join(ev["rejection_reasons"])) if ev["rejected"] else ev["severity_label"].upper()
        text = (f"[{ev['stage']}] event {ev['event_id']}: {status} | {ev['n_hits']} hit(s), peak "
            f"{ev['peak_linear_accel_g']:.0f} g, HIC15 {ev['hic15']:.0f}, BrIC {ev['bric']:.2f}, "
            f"{ev['duration_s'] * 1e3:.1f} ms, worn={ev['worn']}, free_fall={ev['free_fall']}, "
            f"latency {ev['detection_latency_s'] * 1e3:.1f} ms")
        if not ev["rejected"] and ev["severity"] >= 2:  # rclpy needs one severity per call site
            self.get_logger().warn(text)
        else:
            self.get_logger().info(text)


def main(args=None):
    rclpy.init(args=args)
    node = DetectorNode()
    try:
        spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        for ev in node.det.flush():
            node._publish(ev)
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
