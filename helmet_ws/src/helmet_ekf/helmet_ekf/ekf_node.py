"""ROS 2 node: head-orientation error-state EKF.

Subscribes
  /imu/data_raw     sensor_msgs/Imu       gyro + accel, 1 kHz, head frame (FLU)
  /sim/scenario     std_msgs/String JSON  only if sim_calibration:=true (sim-only set-down cal)
Publishes (stamped with the IMU sample time)
  /ekf/orientation   geometry_msgs/QuaternionStamped   world <- head (frame_id world)
  /ekf/linear_accel  geometry_msgs/Vector3Stamped      head frame, m/s^2, gravity removed
  /ekf/imu           sensor_msgs/Imu                   orientation + covariance, bias-corrected
                                                       gyro, calibrated accel
  /ekf/gyro_bias     geometry_msgs/Vector3Stamped      rad/s
  /ekf/accel_gated   std_msgs/Bool                     True while accel updates are skipped

All filter logic lives in helmet_ekf.ekf.EkfRunner; this node only converts messages.
World yaw = the rider's heading when the filter initialised (no magnetometer yet).
"""
from __future__ import annotations

import json

import numpy as np
import rclpy
from geometry_msgs.msg import QuaternionStamped, Vector3Stamped
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import Imu
from std_msgs.msg import Bool, String

from .calibration import setdown_calibration, simulate_setdown
from .ekf import EkfParams, EkfRunner
from .quat import to_ros_xyzw


def _sec(stamp):
    return stamp.sec + stamp.nanosec * 1e-9


class EkfNode(Node):
    def __init__(self):
        super().__init__("helmet_ekf")
        d = self.declare_parameter
        self.params = EkfParams(
            accel_motion_mps2=float(d("accel_motion_mps2", 0.05).value),
            gate_threshold_g=float(d("gate_threshold_g", 0.1).value),
            accel_every=int(d("accel_every", 10).value),
            init_samples=int(d("init_samples", 200).value),
            init_yaw_deg=float(d("init_yaw_deg", 0.0).value),
            accel_bias=np.array(d("accel_bias", [0.0, 0.0, 0.0]).value, float),
            gyro_bias0=np.array(d("gyro_bias", [0.0, 0.0, 0.0]).value, float),
        )
        if bool(d("calibrated", False).value):
            self.params.gyro_bias0_std = 1e-3
        self.pub_stride = max(1, int(round(1000.0 / float(d("publish_rate_hz", 100.0).value))))
        self.sim_cal = bool(d("sim_calibration", False).value)
        self.sim_cal_seed = int(d("sim_calibration_seed", 0).value)

        self.runner = EkfRunner(self.params) if not self.sim_cal else None
        self.n = 0
        self.last_gated = None

        qos = QoSProfile(depth=5000, reliability=ReliabilityPolicy.RELIABLE)
        latched = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE,
                             durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.create_subscription(Imu, "/imu/data_raw", self._imu, qos)
        if self.sim_cal:
            self.create_subscription(String, "/sim/scenario", self._scenario, latched)
            self.get_logger().info("sim_calibration: waiting for /sim/scenario before starting")
        self.p_ori = self.create_publisher(QuaternionStamped, "/ekf/orientation", qos)
        self.p_lin = self.create_publisher(Vector3Stamped, "/ekf/linear_accel", qos)
        self.p_imu = self.create_publisher(Imu, "/ekf/imu", qos)
        self.p_bias = self.create_publisher(Vector3Stamped, "/ekf/gyro_bias", qos)
        self.p_gate = self.create_publisher(Bool, "/ekf/accel_gated", 10)

    # ------------------------------------------------------------------ sim-only calibration
    def _scenario(self, msg: String):
        if self.runner is not None:
            return
        meta = json.loads(msg.data).get("sensor_meta", {})
        g0 = np.array(meta.get("gyro", {}).get("initial_bias_rad_s", [0.0, 0.0, 0.0]), float)
        rng = np.random.default_rng(self.sim_cal_seed)
        acc_A, acc_B, gyr, tilt = simulate_setdown(meta, g0, rng)
        ba, bg = setdown_calibration(acc_A, acc_B, gyr)
        self.params.accel_bias, self.params.gyro_bias0, self.params.gyro_bias0_std = ba, bg, 1e-3
        self.runner = EkfRunner(self.params)
        self.get_logger().info(f"sim set-down calibration (surface {tilt:.2f} deg): "
                               f"accel bias {np.round(ba, 3)} m/s^2, gyro bias {np.round(bg * 1e3, 2)} mrad/s")

    # ------------------------------------------------------------------ main loop
    def _imu(self, m: Imu):
        if self.runner is None:
            return
        r = self.runner
        was_init, resets = r.initialized, r.n_resets
        w, a = m.angular_velocity, m.linear_acceleration
        r.step(_sec(m.header.stamp), (w.x, w.y, w.z), (a.x, a.y, a.z))
        if r.n_resets != resets:
            self.get_logger().warn("IMU time jumped backwards (sim restarted?): re-initialising")
            self.last_gated = None
        if not r.initialized:
            return
        if not was_init:
            self.get_logger().info("EKF initialised from accelerometer tilt (yaw = initial heading)")
        self.n += 1
        if r.gated != self.last_gated:
            self.p_gate.publish(Bool(data=bool(r.gated)))
            self.last_gated = r.gated
        if self.n % self.pub_stride == 0:
            self._publish(m, np.array([w.x, w.y, w.z]))

    def _publish(self, m: Imu, gyro):
        r = self.runner
        hdr = m.header
        o = QuaternionStamped()
        o.header.stamp, o.header.frame_id = hdr.stamp, "world"
        o.quaternion.x, o.quaternion.y, o.quaternion.z, o.quaternion.w = to_ros_xyzw(r.q)
        self.p_ori.publish(o)

        la = r.linear_accel()
        v = Vector3Stamped()
        v.header.stamp, v.header.frame_id = hdr.stamp, "head"
        v.vector.x, v.vector.y, v.vector.z = map(float, la)
        self.p_lin.publish(v)

        bb = Vector3Stamped()
        bb.header.stamp, bb.header.frame_id = hdr.stamp, "head"
        bb.vector.x, bb.vector.y, bb.vector.z = map(float, r.b)
        self.p_bias.publish(bb)

        im = Imu()
        im.header.stamp, im.header.frame_id = hdr.stamp, "head"
        im.orientation.x, im.orientation.y, im.orientation.z, im.orientation.w = to_ros_xyzw(r.q)
        im.orientation_covariance = [float(x) for x in r.P[:3, :3].ravel()]   # local (head-frame) error
        wc = gyro - r.b
        im.angular_velocity.x, im.angular_velocity.y, im.angular_velocity.z = map(float, wc)
        im.angular_velocity_covariance = m.angular_velocity_covariance
        ac = r.accel_cal
        im.linear_acceleration.x, im.linear_acceleration.y, im.linear_acceleration.z = map(float, ac)
        im.linear_acceleration_covariance = m.linear_acceleration_covariance
        self.p_imu.publish(im)


def main(args=None):
    rclpy.init(args=args)
    node = EkfNode()
    try:
        try:
            from impact_detection.ros_util import spin   # EventsExecutor: keeps 1 kHz real-time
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
