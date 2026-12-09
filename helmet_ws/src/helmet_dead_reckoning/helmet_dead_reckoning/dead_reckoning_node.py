"""dead_reckoning_node (Mike): head motion over each impact, for the crash report.

Mike's design: keep a rolling buffer of every sample all the time; when the detector's final event
arrives, slice the window out of the buffer and compute everything once with numpy
(helmet_dead_reckoning.motion.head_motion), then publish one JSON message per impact.

Subscribes (reliable, depth 5000, header stamps = sim time)
  /imu/data_raw      sensor_msgs/Imu              1 kHz specific force + gyro, head frame
  /imu/high_g        sensor_msgs/Imu              1 kHz +-200 g accel (used where data_raw clips)
  /ekf/orientation   geometry_msgs/QuaternionStamped  100 Hz, world <- head (Mack's EKF)
  /impact/event_json std_msgs/String              detector events: acts on stage "final", not rejected
Publishes
  /head_motion/metrics  std_msgs/String           JSON, format in docs/INTERFACES.md
"""
from __future__ import annotations

import json
import time
from collections import deque

import numpy as np
import rclpy
from rclpy.clock import Clock, ClockType
from geometry_msgs.msg import QuaternionStamped
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import Imu
from std_msgs.msg import String

from .motion import DrConfig, head_motion


def _sec(stamp):
    return stamp.sec + stamp.nanosec * 1e-9


class DeadReckoningNode(Node):
    def __init__(self):
        super().__init__("dead_reckoning")
        p = self.declare_parameter
        buf_s = float(p("buffer_s", 15.0).value)          # a merged event can last up to ~10 s
        imu_hz = float(p("imu_rate_hz", 1000.0).value)
        self.cfg = DrConfig(window_after_s=float(p("window_after_s", 2.0).value),
                            accel_range_g=float(p("accel_range_g", 16.0).value))
        # The logger writes 1 s after the event when every topic is up to date, and waits (up to
        # 15 s) while any is behind; the window is ready at the same moment, so wait that long too
        self.max_wait_s = float(p("max_wait_s", 5.0).value)
        n_imu, n_ekf = int(buf_s * imu_hz), int(buf_s * 100.0) + 100
        self.imu = deque(maxlen=n_imu)       # (t, ax, ay, az, gx, gy, gz)
        self.hg = deque(maxlen=n_imu)        # (t, ax, ay, az)
        self.ori = deque(maxlen=n_ekf)       # (t, w, x, y, z)
        self.pending = []                    # [event, sim time it arrived]
        self._last_sim, self._last_sim_wall = None, time.monotonic()
        self.done = set()

        qos = QoSProfile(depth=5000, reliability=ReliabilityPolicy.RELIABLE)
        self.create_subscription(Imu, "/imu/data_raw", self._imu, qos)
        self.create_subscription(Imu, "/imu/high_g", self._hg, qos)
        self.create_subscription(QuaternionStamped, "/ekf/orientation", self._ori, qos)
        self.create_subscription(String, "/impact/event_json", self._event, 50)
        self.pub = self.create_publisher(String, "/head_motion/metrics", 10)
        # wall-clock timer, so the "simulation stopped" fallback still runs when /clock stops
        self.create_timer(0.02, self._tick, clock=Clock(clock_type=ClockType.STEADY_TIME))
        self.get_logger().info("Dead reckoning node started: waiting for final impact events")

    # ---- buffers: every sample, keyed by its header stamp
    def _imu(self, m: Imu):
        a, w = m.linear_acceleration, m.angular_velocity
        self.imu.append((_sec(m.header.stamp), a.x, a.y, a.z, w.x, w.y, w.z))

    def _hg(self, m: Imu):
        a = m.linear_acceleration
        self.hg.append((_sec(m.header.stamp), a.x, a.y, a.z))

    def _ori(self, m: QuaternionStamped):
        q = m.quaternion
        self.ori.append((_sec(m.header.stamp), q.w, q.x, q.y, q.z))

    # ---- events
    def _event(self, msg: String):
        try:
            ev = json.loads(msg.data)
        except json.JSONDecodeError:
            return
        if ev.get("stage") != "final" or ev.get("rejected") or ev.get("event_id") in self.done:
            return
        self.pending.append([ev, self._now()])
        self._tick()

    def _now(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def _tick(self):
        now, wall = self._now(), time.monotonic()
        if now != self._last_sim:
            self._last_sim, self._last_sim_wall = now, wall
        stalled = wall - self._last_sim_wall > 3.0     # /clock stopped: the simulation is over
        keep = []
        for ev, t_arr in self.pending:
            t1 = float(ev.get("t_end", ev["t_onset"])) + self.cfg.window_after_s
            ready = self.imu and self.ori and self.imu[-1][0] >= t1 and self.ori[-1][0] >= t1 - 0.02
            if ready or stalled or now - t_arr > self.max_wait_s:
                self._compute(ev, late=not ready)
            else:
                keep.append([ev, t_arr])          # topics can arrive a little late under load
        self.pending = keep

    def _compute(self, ev, late=False):
        eid = ev.get("event_id")
        self.done.add(eid)
        if not self.imu or not self.ori:
            self.get_logger().warn(f"event {eid}: no IMU / EKF data buffered, nothing published")
            return
        imu = np.array(self.imu)
        ori = np.array(self.ori)
        t = imu[:, 0]
        hg = None
        if self.hg:
            h = np.array(self.hg)
            idx = np.clip(np.searchsorted(h[:, 0], t), 0, len(h) - 1)   # same 1 kHz clock
            hg = h[idx, 1:4]
        out = head_motion(ev, t, imu[:, 1:4], imu[:, 4:7], ori[:, 0], ori[:, 1:5], hg, self.cfg,
                          partial_ok=late)
        if out is None:
            self.get_logger().warn(f"event {eid}: buffers don't cover the window"
                                   f"{' (gave up waiting)' if late else ''}, nothing published")
            return
        self.pub.publish(String(data=json.dumps(out)))
        if not out["window_complete"]:
            w = out["window_s"]
            self.get_logger().warn(f"event {eid}: data arrived late, used {w[1] - w[0]:.2f} s of the window")
        d = out["displacement_m"]
        moved = (f"displacement [{d[0]:.2f}, {d[1]:.2f}, {d[2]:.2f}] m, head speed at impact "
                 f"{out['impact_speed_mps']:.1f} m/s" if d is not None
                 else "still moving at the end of the window: no displacement")
        self.get_logger().info(f"event {eid}: {moved}, rotation {out['net_rotation_deg']:.0f} deg net / "
                               f"{out['total_rotation_deg']:.0f} deg total")


def main(args=None):
    rclpy.init(args=args)
    node = DeadReckoningNode()
    try:
        try:
            from impact_detection.ros_util import spin   # EventsExecutor: keeps up with 1 kHz
            spin(node)
        except ImportError:
            rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
