"""helmet_imu_bridge node: builds /helmet/imu (Maggie's impact_estimator input) from the real
pipeline instead of simulator ground truth.

  /imu/data_raw     gyro + low-g accel (1 kHz)
  /imu/high_g       used on samples where the +-16 g accel clips (dual-range IMU behaviour)
  /ekf/orientation  Mack's EKF, world <- head (100 Hz), interpolated (slerp) to each IMU stamp
  /sim/helmet_pressure  PressureArray from the sim (raw)
  -> /helmet/imu       sensor_msgs/Imu, frame helmet_link, orientation filled
  -> /helmet/pressure  forwarded right after the IMU sample with the same stamp, so
                       helmet_impact always has the IMU data for a pressure sample first

Each IMU sample is published as soon as it arrives, with the EKF orientation interpolated
(slerp) to its stamp when the EKF is already past it, else the newest EKF orientation (at
100 Hz that is at most ~10 ms old, negligible for removing gravity). Publishing at once keeps
/helmet/imu in step with /helmet/pressure: holding samples for the next EKF output made the
IMU arrive after the pressure, so helmet_impact computed HIC before the pulse was in its
buffer. Nothing is published until the EKF has initialised.
Run the sim with publish_helmet_imu:=false when this node is used.
"""
from __future__ import annotations

import math
from collections import deque

import rclpy
from geometry_msgs.msg import QuaternionStamped
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import Imu

from helmet_msgs.msg import PressureArray

from .ros_util import spin, stamp_to_sec

G0 = 9.80665


def slerp(q0, q1, u: float):
    """Spherical interpolation of [x, y, z, w] quaternions, u in [0, 1]."""
    d = sum(a * b for a, b in zip(q0, q1))
    if d < 0.0:  # take the short way round
        q1, d = [-c for c in q1], -d
    if d > 0.9995:
        q = [a + u * (b - a) for a, b in zip(q0, q1)]
    else:
        th = math.acos(max(-1.0, min(1.0, d)))
        s0, s1 = math.sin((1 - u) * th) / math.sin(th), math.sin(u * th) / math.sin(th)
        q = [s0 * a + s1 * b for a, b in zip(q0, q1)]
    n = math.sqrt(sum(c * c for c in q)) or 1.0
    return [c / n for c in q]


class ImuBridge(Node):
    def __init__(self):
        super().__init__("helmet_imu_bridge")
        p = self.declare_parameter
        self.frame = p("frame_id", "helmet_link").value
        self.clip = float(p("lowg_range_g", 16.0).value) * G0 * float(p("saturation_frac", 0.98).value)

        qos = QoSProfile(depth=5000, reliability=ReliabilityPolicy.RELIABLE)
        self.pending: deque = deque()      # IMU messages waiting for orientation
        self.ori: deque = deque(maxlen=400)  # (t, [x, y, z, w])
        self.high_g: dict = {}             # stamp ns -> (x, y, z)
        self.create_subscription(Imu, "/imu/data_raw", self._imu, qos)
        self.create_subscription(Imu, "/imu/high_g", self._hg, qos)
        self.create_subscription(QuaternionStamped, "/ekf/orientation", self._ori, qos)
        self.pub = self.create_publisher(Imu, "/helmet/imu", qos)
        self.pressure_in: deque = deque()
        self.last_imu_ns = -1
        self.create_subscription(PressureArray, p("pressure_in", "/sim/helmet_pressure").value,
                                 self._pressure, qos)
        self.p_pressure = self.create_publisher(PressureArray, "/helmet/pressure", qos)
        self.n_fused = 0
        self.last_hg_ns = -1
        self.get_logger().info("helmet_imu_bridge: /helmet/imu = IMU + high-g on clipping + EKF orientation")

    @staticmethod
    def _ns(stamp) -> int:
        return int(stamp.sec) * 1_000_000_000 + int(stamp.nanosec)

    def _hg(self, m: Imu):
        a = m.linear_acceleration
        ns = self._ns(m.header.stamp)
        self.high_g[ns] = (a.x, a.y, a.z)
        self.last_hg_ns = max(self.last_hg_ns, ns)
        if len(self.high_g) > 4000:
            for k in sorted(self.high_g)[:2000]:
                del self.high_g[k]
        self._release(force=True)  # a clipped IMU sample may be waiting for this

    def _ori(self, m: QuaternionStamped):
        q = m.quaternion
        self.ori.append((stamp_to_sec(m.header.stamp), [q.x, q.y, q.z, q.w]))
        self._release(force=True)  # flush anything held before the EKF initialised

    def _imu(self, m: Imu):
        self.pending.append(m)
        while len(self.pending) > 2000:  # EKF not up yet: keep only the last 2 s
            self.pending.popleft()
        self._release(force=True)

    def _pressure(self, m: PressureArray):
        self.pressure_in.append(m)
        self._forward_pressure()

    def _forward_pressure(self):
        """Forward pressure samples whose IMU sample (same or earlier stamp) is already out."""
        while self.pressure_in and self._ns(self.pressure_in[0].header.stamp) <= self.last_imu_ns:
            self.p_pressure.publish(self.pressure_in.popleft())
        while len(self.pressure_in) > 2000:  # IMU path stalled: don't hold pressure forever
            self.p_pressure.publish(self.pressure_in.popleft())

    def _orientation_at(self, t: float, force: bool):
        if not self.ori:
            return None
        if self.ori[-1][0] < t:
            return self.ori[-1][1] if force else None
        if self.ori[0][0] >= t:
            return self.ori[0][1]
        for i in range(len(self.ori) - 1, 0, -1):  # the bracket is almost always near the end
            ta, qa = self.ori[i - 1]
            tb, qb = self.ori[i]
            if ta <= t <= tb:
                return slerp(qa, qb, 0.0 if tb == ta else (t - ta) / (tb - ta))
        return self.ori[-1][1]

    def _release(self, force: bool):
        while self.pending:
            m = self.pending[0]
            t = stamp_to_sec(m.header.stamp)
            q = self._orientation_at(t, force)
            if q is None:
                return
            a = m.linear_acceleration
            ns = self._ns(m.header.stamp)
            clipped = max(abs(a.x), abs(a.y), abs(a.z)) >= self.clip
            if clipped and ns not in self.high_g and self.last_hg_ns < ns and len(self.pending) < 50:
                return  # wait for this sample's high-g reading (arrives just after the low-g one)
            self.pending.popleft()
            out = Imu()
            out.header.stamp = m.header.stamp
            out.header.frame_id = self.frame
            out.orientation.x, out.orientation.y, out.orientation.z, out.orientation.w = q
            out.angular_velocity = m.angular_velocity
            out.angular_velocity_covariance = m.angular_velocity_covariance
            out.linear_acceleration = a
            if clipped:
                hg = self.high_g.get(ns)
                if hg is not None:
                    out.linear_acceleration.x, out.linear_acceleration.y, out.linear_acceleration.z = hg
                    self.n_fused += 1
            out.linear_acceleration_covariance = m.linear_acceleration_covariance
            self.pub.publish(out)
            self.last_imu_ns = max(self.last_imu_ns, self._ns(m.header.stamp))
            self._forward_pressure()


def main(args=None):
    rclpy.init(args=args)
    node = ImuBridge()
    try:
        spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
