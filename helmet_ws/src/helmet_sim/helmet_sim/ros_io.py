"""Build ROS messages from a SimResult. Shared by sim_node (live) and export (rosbag2)."""
from __future__ import annotations

import json

import numpy as np
from geometry_msgs.msg import Point, PoseStamped, TransformStamped
from sensor_msgs.msg import Imu, MagneticField
from std_msgs.msg import String

from helmet_msgs.msg import FsrArray, FsrLayout, GroundTruth, ImpactLabel, ImpactLabelArray, PressureArray
from impact_detection.ros_util import sec_to_stamp, to_json

# Topic name -> ROS type string, the Level-1 interface.
TOPICS = {
    "/imu/data_raw": "sensor_msgs/msg/Imu",
    "/imu/high_g": "sensor_msgs/msg/Imu",
    "/imu/mag": "sensor_msgs/msg/MagneticField",
    "/fsr/array": "helmet_msgs/msg/FsrArray",
    "/fsr/layout": "helmet_msgs/msg/FsrLayout",
    "/ground_truth/state": "helmet_msgs/msg/GroundTruth",
    "/ground_truth/pose": "geometry_msgs/msg/PoseStamped",
    "/sim/labels": "helmet_msgs/msg/ImpactLabelArray",
    "/sim/scenario": "std_msgs/msg/String",
    # Maggie's impact_estimator inputs (helmet_impact)
    "/helmet/pressure": "helmet_msgs/msg/PressureArray",
    "/helmet/imu": "sensor_msgs/msg/Imu",
}
LATCHED = {"/fsr/layout", "/sim/labels", "/sim/scenario"}


def _imu_cov(var):
    return np.array([var, 0.0, 0.0, 0.0, var, 0.0, 0.0, 0.0, var], dtype=np.float64)


class MessageFactory:
    def __init__(self, res, t_offset: float, world_frame="world", head_frame="head", imu_frame="helmet_imu",
                 helmet_imu_fused: bool = True):
        self.res = res
        self.off = float(t_offset)
        self.world_frame, self.head_frame, self.imu_frame = world_frame, head_frame, imu_frame
        s = res.sensors
        sc = res.scenario.get("sensors") or {}
        from .sensor_models import SensorConfig
        cfg = SensorConfig.from_dict(sc)
        G = 9.80665
        self._acc_cov = _imu_cov((cfg.accel.noise_g * G) ** 2)
        self._hg_cov = _imu_cov((cfg.high_g.noise_g * G) ** 2)
        self._gyr_cov = _imu_cov(cfg.gyro.noise_rad_s ** 2)
        self._mag_cov = _imu_cov(cfg.mag.noise_t ** 2)
        self.t = s["t"]
        self.n = self.t.size
        # plain lists: per-element access is much cheaper than numpy scalars in the publish loop
        self._acc = s["accel"].tolist()
        self._gyr = s["gyro"].tolist()
        self._hg = s["high_g"].tolist() if "high_g" in s else None
        self._fsr = s["fsr"].astype(np.float32) if "fsr" in s else None
        # pressure (kPa) = force on a sensor / shell area it stands for (Maggie's convention)
        self._kpa = (s["fsr"] / s["layout"]["area_m2"][None, :] / 1000.0).astype(np.float32) if "fsr" in s else None
        self._q = res.truth_out["q"].tolist()
        # /helmet/imu accel: low-g, but samples where the low-g part clips (>= 98 % of range) are
        # replaced by the high-g reading -- what a dual-range IMU (e.g. ST LSM6DSV320X) does
        self._acc_helmet = self._acc
        if helmet_imu_fused and "high_g" in s:
            rng = cfg.accel.range_g * G * 0.98
            clip = np.any(np.abs(s["accel"]) >= rng, axis=1)
            fused = np.where(clip[:, None], s["high_g"], s["accel"])
            self._acc_helmet = fused.tolist()
        self.mag_t = s.get("mag_t", np.zeros(0))

    def stamp(self, t_rel):
        return sec_to_stamp(self.off + float(t_rel))

    # ---- per-sample sensor messages
    def imu(self, k) -> Imu:
        s = self.res.sensors
        m = Imu()
        m.header.stamp = self.stamp(self.t[k])
        m.header.frame_id = self.imu_frame
        m.orientation_covariance[0] = -1.0  # no orientation (raw IMU)
        a, w = self._acc[k], self._gyr[k]
        la, av = m.linear_acceleration, m.angular_velocity
        la.x, la.y, la.z = a
        av.x, av.y, av.z = w
        m.linear_acceleration_covariance = self._acc_cov
        m.angular_velocity_covariance = self._gyr_cov
        return m

    def high_g(self, k) -> Imu:
        a = self._hg[k]
        m = Imu()
        m.header.stamp = self.stamp(self.t[k])
        m.header.frame_id = self.imu_frame
        m.orientation_covariance[0] = -1.0
        m.angular_velocity_covariance[0] = -1.0  # accelerometer only
        la = m.linear_acceleration
        la.x, la.y, la.z = a
        m.linear_acceleration_covariance = self._hg_cov
        return m

    def pressure(self, k) -> PressureArray:
        m = PressureArray()
        m.header.stamp = self.stamp(self.t[k])
        m.header.frame_id = "helmet_link"
        m.pressure_kpa = self._kpa[k]
        return m

    def helmet_imu(self, k) -> Imu:
        """/imu/data_raw plus orientation, for Maggie's node (helmet_link frame). Orientation is
        GROUND TRUTH until Mack's EKF provides it."""
        m = self.imu(k)
        m.header.frame_id = "helmet_link"
        la = m.linear_acceleration
        la.x, la.y, la.z = self._acc_helmet[k]
        w, x, y, z = self._q[k]
        o = m.orientation
        o.x, o.y, o.z, o.w = x, y, z, w
        m.orientation_covariance[0] = 0.0
        return m

    def mag(self, j) -> MagneticField:
        b = self.res.sensors["mag"][j]
        m = MagneticField()
        m.header.stamp = self.stamp(self.mag_t[j])
        m.header.frame_id = self.imu_frame
        m.magnetic_field.x, m.magnetic_field.y, m.magnetic_field.z = float(b[0]), float(b[1]), float(b[2])
        m.magnetic_field_covariance = self._mag_cov
        return m

    def fsr(self, k) -> FsrArray:
        m = FsrArray()
        m.header.stamp = self.stamp(self.t[k])
        m.header.frame_id = self.head_frame
        m.force = self._fsr[k]
        return m

    def gt_state(self, k) -> GroundTruth:
        tr = self.res.truth_out
        m = GroundTruth()
        m.header.stamp = self.stamp(self.t[k])
        m.header.frame_id = self.world_frame
        q = tr["q"][k]
        m.orientation.w, m.orientation.x, m.orientation.y, m.orientation.z = (float(q[0]), float(q[1]), float(q[2]), float(q[3]))
        for fld, key in (("position", "p"), ("velocity", "v"), ("linear_accel_world", "a_w"),
                         ("linear_accel_body", "a_b"), ("angular_velocity", "w_b"), ("angular_accel", "alpha_b")):
            v = tr[key][k]
            tgt = getattr(m, fld)
            tgt.x, tgt.y, tgt.z = float(v[0]), float(v[1]), float(v[2])
        if tr.get("gyro_bias") is not None:
            b = tr["gyro_bias"][k]
            m.gyro_bias.x, m.gyro_bias.y, m.gyro_bias.z = float(b[0]), float(b[1]), float(b[2])
        m.worn = bool(tr["worn"][k])
        m.phase = tr["phase_names"][int(tr["phase"][k])]
        m.active_impact_id = int(tr["impact_id"][k])
        return m

    def gt_pose(self, k) -> PoseStamped:
        tr = self.res.truth_out
        m = PoseStamped()
        m.header.stamp = self.stamp(self.t[k])
        m.header.frame_id = self.world_frame
        p, q = tr["p"][k], tr["q"][k]
        m.pose.position.x, m.pose.position.y, m.pose.position.z = float(p[0]), float(p[1]), float(p[2])
        m.pose.orientation.w, m.pose.orientation.x, m.pose.orientation.y, m.pose.orientation.z = map(float, q)
        return m

    def tf(self, k) -> TransformStamped:
        tr = self.res.truth_out
        m = TransformStamped()
        m.header.stamp = self.stamp(self.t[k])
        m.header.frame_id = self.world_frame
        m.child_frame_id = self.head_frame
        p, q = tr["p"][k], tr["q"][k]
        m.transform.translation.x, m.transform.translation.y, m.transform.translation.z = map(float, p)
        m.transform.rotation.w, m.transform.rotation.x, m.transform.rotation.y, m.transform.rotation.z = map(float, q)
        return m

    def imu_static_tf(self) -> TransformStamped:
        m = TransformStamped()
        m.header.stamp = self.stamp(0.0)
        m.header.frame_id = self.head_frame
        m.child_frame_id = self.imu_frame
        r = (self.res.scenario.get("sensors") or {}).get("imu_lever_arm_m", [0.0, 0.0, 0.0])
        m.transform.translation.x, m.transform.translation.y, m.transform.translation.z = map(float, r)
        m.transform.rotation.w = 1.0
        return m

    # ---- latched
    def layout(self) -> FsrLayout:
        lay = self.res.sensors["layout"]
        m = FsrLayout()
        m.header.stamp = self.stamp(0.0)
        m.header.frame_id = self.head_frame
        m.name = list(lay["names"])
        m.azimuth_deg = [float(x) for x in lay["azimuth_deg"]]
        m.elevation_deg = [float(x) for x in lay["elevation_deg"]]
        m.position = [Point(x=float(p[0]), y=float(p[1]), z=float(p[2])) for p in lay["position"]]
        m.shell_radius_m = float(lay["shell_radius_m"])
        m.spread_sigma_deg = float(lay["spread_sigma_deg"])
        return m

    def labels(self) -> ImpactLabelArray:
        arr = ImpactLabelArray()
        arr.header.stamp = self.stamp(0.0)
        arr.header.frame_id = self.head_frame
        arr.scenario = str(self.res.scenario.get("name", ""))
        arr.seed = int(self.res.scenario.get("seed", 0))
        for L in self.res.labels:
            m = ImpactLabel()
            m.id = int(L["id"])
            m.kind = L["kind"]
            m.should_detect, m.dont_care, m.worn, m.contact = (bool(L["should_detect"]), bool(L["dont_care"]),
                                                              bool(L["worn"]), bool(L["contact"]))
            m.onset = self.stamp(L["t_onset"])
            m.peak = self.stamp(L["t_peak"])
            for k in ("duration_s", "peak_linear_accel_g", "peak_angular_velocity", "peak_angular_accel",
                      "hic15", "gsi", "bric", "azimuth_deg", "elevation_deg", "contact_force_n",
                      "contact_normal_force_n", "contact_tangential_force_n", "delta_v_mps"):
                setattr(m, k, float(L[k]))
            m.severity = int(L["severity"])
            m.severity_label = L["severity_label"]
            m.direction.x, m.direction.y, m.direction.z = map(float, L["direction"])
            m.location.x, m.location.y, m.location.z = map(float, L["location"])
            arr.labels.append(m)
        return arr

    def scenario_msg(self) -> String:
        return String(data=json.dumps(dict(scenario=self.res.scenario, time_offset=self.off,
                                           sensor_meta=self.res.sensors.get("sensor_meta", {})), default=str))

    def labels_json(self) -> str:
        return to_json(dict(scenario=self.res.scenario.get("name"), seed=self.res.scenario.get("seed"),
                            time_offset=self.off, labels=[dict(L, t_onset_abs=L["t_onset"] + self.off) for L in self.res.labels]))
