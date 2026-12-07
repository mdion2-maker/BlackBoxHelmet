"""helmet_sim node: precomputes a scenario, then streams it in (scaled) real time.

All messages carry simulation timestamps (start_time + t). The node also publishes /clock so the
rest of the system can run with use_sim_time:=true; it keeps ticking /clock for `linger_s` after
the data ends so timers (EMS countdown, logger) can finish.
"""
from __future__ import annotations

import time

import rclpy
import yaml
from rclpy.clock import Clock, ClockType
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from rclpy.serialization import serialize_message
from rosgraph_msgs.msg import Clock as ClockMsg
from geometry_msgs.msg import PoseStamped
from sensor_msgs.msg import Imu, MagneticField
from std_msgs.msg import String
from tf2_ros import StaticTransformBroadcaster, TransformBroadcaster

from helmet_msgs.msg import FsrArray, FsrLayout, GroundTruth, ImpactLabelArray, PressureArray

from impact_detection.ros_util import spin

from .ros_io import MessageFactory
from .simulator import simulate


class HelmetSim(Node):
    def __init__(self):
        super().__init__("helmet_sim")
        p = self.declare_parameter
        self.scenario = p("scenario", "motorcycle_crash").value
        self.seed = int(p("seed", 0).value)
        self.rtf = float(p("real_time_factor", 1.0).value)
        start_time = float(p("start_time", -1.0).value)
        self.loop = bool(p("loop", False).value)
        self.linger = float(p("linger_s", 30.0).value)
        self.exit_on_finish = bool(p("exit_on_finish", False).value)
        self.pub_gt = bool(p("publish_ground_truth", True).value)
        self.pub_clock = bool(p("publish_clock", True).value)
        tf_rate = float(p("tf_rate_hz", 50.0).value)
        # live ground truth is decimated to keep Python subscribers real-time; bags from
        # `ros2 run helmet_sim generate` always contain full-rate truth
        gt_rate = float(p("ground_truth_rate_hz", 100.0).value)
        self.pub_maggie = bool(p("publish_helmet_topics", True).value)  # /helmet/pressure, /helmet/imu
        # /helmet/imu with ground-truth orientation; off when helmet_imu_bridge builds it from the EKF
        self.pub_helmet_imu = self.pub_maggie and bool(p("publish_helmet_imu", True).value)
        # with the bridge, pressure goes to a raw topic and the bridge forwards it in step with IMU
        self.pressure_topic = p("helmet_pressure_topic", "/helmet/pressure").value
        overrides_s = p("overrides", "").value
        overrides = yaml.safe_load(overrides_s) if overrides_s else None
        if self.get_parameter("use_sim_time").value:
            self.get_logger().warn("helmet_sim publishes /clock itself; run it with use_sim_time:=false")

        t0 = time.time()
        self.res = simulate(self.scenario, self.seed, overrides)
        self.offset = time.time() if start_time < 0 else start_time
        fused = bool(self.declare_parameter("helmet_imu_fused", True).value)
        self.f = MessageFactory(self.res, self.offset, helmet_imu_fused=fused)
        self.get_logger().info(
            f"scenario '{self.scenario}' seed {self.seed}: {self.f.n} samples "
            f"({self.res.scenario.get('duration_s')} s) generated in {time.time() - t0:.2f} s; "
            f"{len(self.res.labels)} labelled impacts; t0 = {self.offset:.3f}")
        for L in self.res.labels:
            self.get_logger().info(f"  label {L['id']}: {L['kind']} at +{L['t_onset']:.3f} s, "
                                   f"{L['peak_linear_accel_g']:.0f} g, HIC15 {L['hic15']:.0f}, {L['severity_label']}")

        sensor_qos = QoSProfile(depth=5000, reliability=ReliabilityPolicy.RELIABLE)
        latched = QoSProfile(depth=1, reliability=ReliabilityPolicy.RELIABLE,
                             durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.p_imu = self.create_publisher(Imu, "/imu/data_raw", sensor_qos)
        self.p_hg = self.create_publisher(Imu, "/imu/high_g", sensor_qos)
        self.p_mag = self.create_publisher(MagneticField, "/imu/mag", sensor_qos)
        self.p_fsr = self.create_publisher(FsrArray, "/fsr/array", sensor_qos)
        if self.pub_maggie:
            self.p_kpa = self.create_publisher(PressureArray, self.pressure_topic, sensor_qos)
            if self.pub_helmet_imu:
                self.p_himu = self.create_publisher(Imu, "/helmet/imu", sensor_qos)
        self.p_layout = self.create_publisher(FsrLayout, "/fsr/layout", latched)
        self.p_labels = self.create_publisher(ImpactLabelArray, "/sim/labels", latched)
        self.p_scn = self.create_publisher(String, "/sim/scenario", latched)
        self.p_labels_json = self.create_publisher(String, "/sim/labels_json", latched)
        if self.pub_gt:
            self.p_gt = self.create_publisher(GroundTruth, "/ground_truth/state", sensor_qos)
            self.p_pose = self.create_publisher(PoseStamped, "/ground_truth/pose", sensor_qos)
        self.p_clock = self.create_publisher(ClockMsg, "/clock", 10) if self.pub_clock else None
        self.tfb = TransformBroadcaster(self) if tf_rate > 0 else None
        self.tf_stride = max(1, int(round(self.res.sensors["fs"] / tf_rate))) if tf_rate > 0 else 0
        self.gt_stride = max(1, int(round(self.res.sensors["fs"] / gt_rate))) if gt_rate > 0 else 1
        self._rtf_log = None
        StaticTransformBroadcaster(self).sendTransform(self.f.imu_static_tf())

        self.p_layout.publish(self.f.layout())
        self.p_labels.publish(self.f.labels())
        self.p_scn.publish(self.f.scenario_msg())
        self.p_labels_json.publish(String(data=self.f.labels_json()))

        self._serialize()
        self.k = 0
        self.wall0 = None
        self.done_wall = None
        self.steady = Clock(clock_type=ClockType.STEADY_TIME)
        self.timer = self.create_timer(0.005, self._tick, clock=self.steady)

    def _serialize(self):
        """Pre-serialise every message so the real-time loop only does publish(bytes)."""
        t0 = time.time()
        f, s = self.f, self.res.sensors
        ser = serialize_message
        n = f.n
        self.q_imu = [ser(f.imu(k)) for k in range(n)]
        self.q_hg = [ser(f.high_g(k)) for k in range(n)] if "high_g" in s else None
        self.q_fsr = [ser(f.fsr(k)) for k in range(n)] if "fsr" in s else None
        self.q_kpa = [ser(f.pressure(k)) for k in range(n)] if (self.pub_maggie and "fsr" in s) else None
        self.q_himu = [ser(f.helmet_imu(k)) for k in range(n)] if self.pub_helmet_imu else None
        # sample index at/after which each mag message is due
        self.mag_at = {}
        for j, tm in enumerate(f.mag_t):
            k = int(min(n - 1, max(0, round((tm - f.t[0]) * self.res.sensors["fs"]))))
            self.mag_at.setdefault(k, []).append(ser(f.mag(j)))
        self.q_gt = {k: (ser(f.gt_state(k)), ser(f.gt_pose(k))) for k in range(0, n, self.gt_stride)} if self.pub_gt else {}
        self.get_logger().info(f"pre-serialised {n} samples in {time.time() - t0:.1f} s")

    def _tick(self):
        now = time.monotonic()
        if self.wall0 is None:
            self.wall0 = now
        f, n = self.f, self.f.n
        t_rel_target = (now - self.wall0) * self.rtf if self.rtf > 0 else float("inf")
        deadline = now + 0.04  # never hog the executor; report lag instead
        while self.k < n and f.t[self.k] <= t_rel_target:
            k = self.k
            self.p_imu.publish(self.q_imu[k])
            if self.q_hg is not None:
                self.p_hg.publish(self.q_hg[k])
            if self.q_fsr is not None:
                self.p_fsr.publish(self.q_fsr[k])
            if self.q_himu is not None:
                self.p_himu.publish(self.q_himu[k])
            if self.q_kpa is not None:  # after the IMU sample, so Maggie's IMU buffer is current
                self.p_kpa.publish(self.q_kpa[k])
            for b in self.mag_at.get(k, ()):
                self.p_mag.publish(b)
            g = self.q_gt.get(k)
            if g is not None:
                self.p_gt.publish(g[0])
                self.p_pose.publish(g[1])
            if self.tfb is not None and k % self.tf_stride == 0:
                self.tfb.sendTransform(f.tf(k))
            self.k += 1
            if (self.k & 63) == 0 and time.monotonic() > deadline:
                break
        if self.k < n:
            self._publish_clock(f.t[max(self.k - 1, 0)])
            if self._rtf_log is None or now - self._rtf_log >= 5.0:
                if self._rtf_log is not None and self.rtf > 0:
                    eff = f.t[self.k - 1] / max(now - self.wall0, 1e-6)
                    behind = eff < 0.9 * self.rtf
                    text = f"sim t = {f.t[self.k - 1]:.1f} s, effective real-time factor {eff:.2f}"
                    if behind:
                        self.get_logger().warn(text + "  (falling behind: lower real_time_factor)")
                    else:
                        self.get_logger().info(text)
                self._rtf_log = now
            return
        # data finished
        if self.loop:
            self.get_logger().info("scenario finished, looping")
            self.offset = time.time()
            self.f.off = self.offset
            self._serialize()
            self.k, self.wall0 = 0, None
            self.p_labels.publish(self.f.labels())
            self.p_labels_json.publish(String(data=self.f.labels_json()))
            return
        if self.done_wall is None:
            self.done_wall = now
            self.get_logger().info(f"scenario data finished; ticking /clock for {self.linger:.0f} s more")
        extra = (now - self.done_wall) * (self.rtf if self.rtf > 0 else 1.0)
        self._publish_clock(f.t[-1] + extra)
        if extra >= self.linger and self.exit_on_finish:
            self.get_logger().info("done")
            self.timer.cancel()
            rclpy.try_shutdown()  # ends spin() cleanly (raising inside a callback is logged as an error)

    def _publish_clock(self, t_rel):
        if self.p_clock is not None:
            self.p_clock.publish(ClockMsg(clock=self.f.stamp(t_rel)))


def main(args=None):
    rclpy.init(args=args)
    node = HelmetSim()
    try:
        spin(node)
    except (KeyboardInterrupt, SystemExit):
        pass
    finally:
        try:
            node.destroy_node()
        except Exception:
            pass
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
