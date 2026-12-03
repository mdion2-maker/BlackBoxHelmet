"""ems_alert node (STUB — never contacts anyone).

Subscribes /impact/event_json (both stages) and /imu/data_raw (immobility + posture).
Publishes  /alert/ems (helmet_msgs/EmsAlert): PENDING -> DISPATCHED, or CANCELLED.
Service    /alert/cancel (std_srvs/Trigger): the rider's "I'm OK" button.
Each alert is also written as JSON under <output_dir>/alerts/.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import Imu
from std_msgs.msg import String
from std_srvs.srv import Trigger

from helmet_msgs.msg import EmsAlert

from .ems import EmsAlertManager, EmsConfig
from .ros_util import alert_to_msg, stamp_to_sec, to_json, spin

G0 = 9.80665


class EmsNode(Node):
    def __init__(self):
        super().__init__("ems_alert")
        p = self.declare_parameter
        cfg = {f: p(f, getattr(EmsConfig(), f)).value for f in EmsConfig.__dataclass_fields__}
        self.mgr = EmsAlertManager(EmsConfig.from_dict(cfg))
        self.out = Path(os.path.expanduser(p("output_dir", "~/helmet_logs").value)) / "alerts"
        self.out.mkdir(parents=True, exist_ok=True)
        self.create_subscription(String, "/impact/event_json", self._event, 50)
        self.create_subscription(Imu, "/imu/data_raw", self._imu,
                                 QoSProfile(depth=5000, reliability=ReliabilityPolicy.RELIABLE))
        self.pub = self.create_publisher(EmsAlert, "/alert/ems", 10)
        self.create_service(Trigger, "/alert/cancel", self._cancel)
        self.create_timer(0.1, self._tick)
        self.get_logger().info(f"EMS alert stub ready (cancel window {self.mgr.cfg.cancel_window_s:.0f} s). "
                               "Cancel with: ros2 service call /alert/cancel std_srvs/srv/Trigger")

    def _now(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def _imu(self, m: Imu):
        a, w = m.linear_acceleration, m.angular_velocity
        self.mgr.on_imu(stamp_to_sec(m.header.stamp), (a.x / G0, a.y / G0, a.z / G0), (w.x, w.y, w.z))

    def _event(self, m: String):
        self._emit(self.mgr.on_event(json.loads(m.data), self._now()))

    def _tick(self):
        self._emit(self.mgr.tick(self._now()))

    def _cancel(self, req, resp):
        out = self.mgr.cancel(self._now())
        self._emit(out)
        resp.success = bool(out)
        resp.message = f"cancelled {len(out)} pending alert(s)" if out else "no pending alert"
        return resp

    def _emit(self, alerts):
        for a in alerts:
            self.pub.publish(alert_to_msg(a, self._now()))
            fn = self.out / f"alert_{a['event_id']:04d}_{a['status'].lower()}.json"
            fn.write_text(to_json(a))
            text = f"[EMS {a['status']}] {a['message']}"
            if a["status"] == "DISPATCHED":  # rclpy needs one severity per call site
                self.get_logger().error(text)
            else:
                self.get_logger().warn(text)


def main(args=None):
    rclpy.init(args=args)
    node = EmsNode()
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
