#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# impact_estimator_node.py - turns helmet sensor data into impacts and a severity score.
#
# Listens to:
#   /helmet/pressure   helmet_msgs/PressureArray   (from the simulation)
#   /helmet/imu        sensor_msgs/Imu             (from the simulation)
#   orientation_topic  geometry_msgs/QuaternionStamped, optional (e.g. /ekf/orientation from
#                      helmet_ekf); empty = take the orientation from /helmet/imu
# Publishes:
#   /helmet/impacts    helmet_msgs/ImpactArray     one per pressure reading
#   /helmet/severity   helmet_msgs/ImpactSeverity  one per pressure reading
#   /impact/location   geometry_msgs/PointStamped  one per impact, when it ends: unit vector
#                      from the head centre toward the hit (team interface, INTERFACES.md)
#   /impact/force      geometry_msgs/Vector3Stamped one per impact: x = peak force, N
#   TF                 world -> helmet_link, from the IMU orientation
# All the math lives in impact_math.py. Settings live in config/sensor_layout.yaml.

from bisect import bisect_left, bisect_right

from geometry_msgs.msg import (Point, PointStamped, QuaternionStamped, TransformStamped, Vector3,
                               Vector3Stamped)
from helmet_msgs.msg import Impact, ImpactArray, ImpactSeverity, PressureArray

import numpy as np
import rclpy
import rclpy.executors
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import Imu
from tf2_ros import TransformBroadcaster

from . import impact_math as im


THRESHOLD_NAMES = [
    'minor_g', 'minor_rot', 'minor_hic',
    'moderate_g', 'moderate_rot', 'moderate_hic',
    'severe_hic', 'severe_si', 'severe_bric', 'severe_icp',
]


def stamp_to_sec(stamp):
    return stamp.sec + stamp.nanosec * 1e-9


class ImpactEstimator(Node):
    def __init__(self, **node_kwargs):
        # node_kwargs go to rclpy's Node (e.g. parameter_overrides, used by the
        # offline evaluation in tools/evaluate_impact.py)
        super().__init__('impact_estimator', **node_kwargs)

        # ---------------- settings (values come from sensor_layout.yaml) ----------------
        self.declare_parameter('helmet_frame', 'helmet_link')
        self.declare_parameter('world_frame', 'world')

        # helmet shape
        self.declare_parameter('shell_semi_axes_m', [0.12, 0.12, 0.12])
        self.declare_parameter('shell_center_m', [0.0, 0.0, 0.0])
        self.declare_parameter('imu_position_m', [0.0, 0.0, 0.0])
        self.declare_parameter('lattice_n', 15)
        self.declare_parameter('min_elevation_deg', -45.0)

        # sensors
        self.declare_parameter('sensor_area_m2', 0.0)      # 0 = work it out from the shape
        self.declare_parameter('pressure_threshold_kpa', 20.0)
        self.declare_parameter('cluster_radius_m', 0.0)    # 0 = work it out from the spacing
        self.declare_parameter('cluster_radius_factor', 1.2)
        self.declare_parameter('match_radius_m', 0.05)
        self.declare_parameter('location_fit', True)       # False = use the centroid
        self.declare_parameter('merge_angle_deg', 60.0)    # one hit = impacts this close
        self.declare_parameter('end_gap_s', 0.01)          # hit over after this long quiet
        # several pressed patches = one hit if a single bump explains them this well
        self.declare_parameter('one_hit_misfit', 0.15)
        # how fast the resting reading is learned while nothing is hitting
        self.declare_parameter('baseline_rate', 0.01)

        # IMU
        self.declare_parameter('imu_includes_gravity', True)
        # '' = orientation from /helmet/imu; '/ekf/orientation' = Mack's EKF. Acceleration
        # always comes from /helmet/imu (it switches to the high-g part when the IMU clips)
        self.declare_parameter('orientation_topic', '')
        self.declare_parameter('imu_buffer_s', 0.1)
        self.declare_parameter('hic_window_s', 0.015)
        self.declare_parameter('accel_cfc', 1000.0)        # SAE J211 filter class
        self.declare_parameter('gyro_cfc', 180.0)          # 0 = no filtering

        # severity thresholds
        self.declare_parameter('minor_g', 65.5)
        self.declare_parameter('minor_rot', 4368.3)
        self.declare_parameter('minor_hic', 67.9)
        self.declare_parameter('moderate_g', 96.0)
        self.declare_parameter('moderate_rot', 7235.0)
        self.declare_parameter('moderate_hic', 160.0)
        self.declare_parameter('severe_hic', 700.0)        # HIC15 limit (team decision)
        self.declare_parameter('severe_si', 1200.0)
        self.declare_parameter('severe_bric', 1.0)
        self.declare_parameter('severe_icp', 237.0)

        # head
        self.declare_parameter('head_semi_axes_m', [0.09975, 0.07715, 0.1311])
        self.declare_parameter('brain_density_kg_m3', 1034.0)
        self.declare_parameter('head_inertia_kg_m2', [0.020732, 0.022605, 0.014968])
        self.declare_parameter('helmet_inertia_factor', 1.92)  # 1.4 kg helmet, see yaml

        # ---------------- read the settings ----------------
        self.helmet_frame = self.get_parameter('helmet_frame').value
        self.world_frame = self.get_parameter('world_frame').value

        self.shell_axes = self.get_parameter('shell_semi_axes_m').value
        self.shell_center = np.array(self.get_parameter('shell_center_m').value)
        self.imu_position = np.array(self.get_parameter('imu_position_m').value)
        lattice_n = self.get_parameter('lattice_n').value
        min_elevation = self.get_parameter('min_elevation_deg').value

        sensor_area = self.get_parameter('sensor_area_m2').value
        self.threshold = self.get_parameter('pressure_threshold_kpa').value
        cluster_radius = self.get_parameter('cluster_radius_m').value
        cluster_factor = self.get_parameter('cluster_radius_factor').value
        match_radius = self.get_parameter('match_radius_m').value
        self.location_fit = self.get_parameter('location_fit').value
        self.one_hit_misfit = self.get_parameter('one_hit_misfit').value
        self.one_hit_cache = (None, None)   # (pressed patches, fitted direction or None)
        self.baseline_rate = self.get_parameter('baseline_rate').value

        self.imu_includes_gravity = self.get_parameter('imu_includes_gravity').value
        self.imu_buffer_s = self.get_parameter('imu_buffer_s').value
        # /helmet/pressure and /helmet/imu are separate topics: under load the IMU reading for a
        # moment can be processed after the pressure reading, so the hit was not in the IMU
        # history yet and HIC read ~0 (Adhi's live test). Each pressure reading's injury
        # measures now wait until the IMU has reached its time stamp (at most imu_wait_s), and
        # use the imu_buffer_s of IMU before that stamp -- exactly the window used when the data
        # arrive in order, so in-order results are unchanged.
        self.declare_parameter('imu_wait_s', 1.0)
        self.declare_parameter('tf_rate_hz', 50.0)
        self.tf_rate_hz = self.get_parameter('tf_rate_hz').value
        self.last_tf_t = -1e18
        self.imu_wait_s = self.get_parameter('imu_wait_s').value
        self.pending_severity = []    # (time, stamp, number of hits, strongest location)
        self.hic_window = self.get_parameter('hic_window_s').value
        self.accel_cfc = self.get_parameter('accel_cfc').value
        self.gyro_cfc = self.get_parameter('gyro_cfc').value

        self.thresholds = {}
        for name in THRESHOLD_NAMES:
            self.thresholds[name] = self.get_parameter(name).value

        self.head_axes = self.get_parameter('head_semi_axes_m').value
        self.brain_density = self.get_parameter('brain_density_kg_m3').value
        bare_head_inertia = np.array(self.get_parameter('head_inertia_kg_m2').value)
        helmet_factor = self.get_parameter('helmet_inertia_factor').value
        # the helmet spins with the head, so it adds to the inertia (Funk et al. 2018)
        self.inertia = helmet_factor * bare_head_inertia

        # ---------------- sensor layout ----------------
        # Fibonacci lattice on the shell, measured from the head centre.
        # Sensor ID k = row k of self.positions = pressure_kpa[k] in PressureArray.
        layout, lattice_i, areas = im.fibonacci_layout(
            lattice_n, self.shell_axes, min_elevation)
        if len(layout) == 0:
            raise ValueError('min_elevation_deg cut away every sensor')
        self.positions = layout + self.shell_center

        # area each sensor stands for (from the shape unless set in the yaml)
        if sensor_area > 0:
            self.sensor_area = sensor_area
        else:
            self.sensor_area = areas

        # how close two pressed sensors must be to count as one hit:
        # just over the widest gap between neighbours (unless set in the yaml)
        spacing = im.nearest_neighbour_spacing(self.positions)
        if cluster_radius > 0:
            self.cluster_radius = cluster_radius
        else:
            self.cluster_radius = cluster_factor * spacing

        self.get_logger().info(
            f'{len(self.positions)} of {lattice_n} lattice points are on the shell, '
            f'neighbour spacing {spacing:.4f} m, cluster radius {self.cluster_radius:.4f} m')
        for k in range(len(self.positions)):
            x, y, z = self.positions[k]
            self.get_logger().info(f'  sensor {k:2d}: x={x: .4f} y={y: .4f} z={z: .4f} m')

        self.tracker = im.ImpactTracker(match_radius)
        # resting reading of each sensor (head pressing on it), learned while nothing
        # is hitting; subtracted before the force and the location fit
        self.baseline = None
        # one summary per real hit, for /impact/location and /impact/force
        self.summaries = im.ImpactSummaries(self.get_parameter('merge_angle_deg').value,
                                            self.get_parameter('end_gap_s').value,
                                            self.shell_center)

        # ---------------- IMU history ----------------
        # helmet orientation in the world (x, y, z, w); "no rotation" until the IMU reports
        self.q_world_helmet = [0.0, 0.0, 0.0, 1.0]
        # the last imu_buffer_s seconds of IMU readings
        self.imu_times = []       # s
        self.imu_accels = []      # head-centre acceleration [x, y, z], m/s^2
        self.imu_omegas = []      # spin speed [x, y, z], rad/s

        # ---------------- publishers and subscribers ----------------
        out_qos = QoSProfile(depth=5000, reliability=ReliabilityPolicy.RELIABLE)
        # 1 kHz outputs: same reliable deep queue as the inputs. With depth 10, readers that fall a
        # little behind (the black-box logger) lost samples, and the IMU-wait releases bursts.
        self.impact_pub = self.create_publisher(ImpactArray, 'helmet/impacts', out_qos)
        self.severity_pub = self.create_publisher(ImpactSeverity, 'helmet/severity', out_qos)
        self.location_pub = self.create_publisher(PointStamped, '/impact/location', 10)
        self.force_pub = self.create_publisher(Vector3Stamped, '/impact/force', 10)
        # Reliable with a deep queue: at 1 kHz per topic, best-effort with depth 5 dropped
        # IMU samples, which made HIC read low (found in Adhi's live test). Matches the
        # simulator's publishers (reliable, depth 5000).
        sensor_qos = QoSProfile(depth=5000, reliability=ReliabilityPolicy.RELIABLE)
        self.create_subscription(PressureArray, 'helmet/pressure', self.pressure_callback,
                                 sensor_qos)
        self.create_subscription(Imu, 'helmet/imu', self.imu_callback, sensor_qos)
        self.orientation_topic = self.get_parameter('orientation_topic').value
        if self.orientation_topic:
            self.create_subscription(QuaternionStamped, self.orientation_topic,
                                     self.orientation_callback, sensor_qos)
            self.get_logger().info(f'orientation from {self.orientation_topic}')
        self.tf_broadcaster = TransformBroadcaster(self)

    def orientation_callback(self, msg):
        o = msg.quaternion
        self.q_world_helmet = [o.x, o.y, o.z, o.w]

    def imu_callback(self, msg):
        if not self.orientation_topic:
            o = msg.orientation
            self.q_world_helmet = [o.x, o.y, o.z, o.w]

        t = stamp_to_sec(msg.header.stamp)
        a = msg.linear_acceleration
        w = msg.angular_velocity
        omega = np.array([w.x, w.y, w.z])

        # take gravity out of the accelerometer reading
        accel_imu = im.linear_accel_helmet([a.x, a.y, a.z], self.q_world_helmet,
                                           self.imu_includes_gravity)

        # move the reading from the IMU to the head centre
        alpha = np.zeros(3)
        if len(self.imu_times) > 0 and t > self.imu_times[-1]:
            alpha = (omega - self.imu_omegas[-1]) / (t - self.imu_times[-1])
        accel_centre = im.accel_at_point(accel_imu, omega, alpha, -self.imu_position)

        # save it, and forget readings older than imu_buffer_s
        self.imu_times.append(t)
        self.imu_accels.append(accel_centre)
        self.imu_omegas.append(omega)
        while t - self.imu_times[0] > self.imu_buffer_s + self.imu_wait_s:
            self.imu_times.pop(0)
            self.imu_accels.pop(0)
            self.imu_omegas.pop(0)

        # publish the helmet's orientation (rotation only, head centre held still), at tf_rate_hz:
        # TF is only for display, and broadcasting it for every 1 kHz IMU reading was a large
        # share of the node's time live (it fell behind and lost readings)
        if t - self.last_tf_t < 1.0 / self.tf_rate_hz:
            self.flush_severity()
            return
        self.last_tf_t = t
        tf = TransformStamped()
        tf.header.stamp = msg.header.stamp
        tf.header.frame_id = self.world_frame
        tf.child_frame_id = self.helmet_frame
        (tf.transform.rotation.x, tf.transform.rotation.y,
         tf.transform.rotation.z, tf.transform.rotation.w) = self.q_world_helmet
        self.tf_broadcaster.sendTransform(tf)

        # injury measures for pressure readings that were waiting for this IMU data
        self.flush_severity()

    def filtered_imu(self, t_end=None):
        # The imu_buffer_s of IMU history up to t_end (default: the newest reading), with the
        # SAE J211 filter applied. Only that window is filtered, so keeping a longer history
        # (for late IMU data) costs nothing extra.
        if t_end is None:
            t_end = self.imu_times[-1] if self.imu_times else 0.0
        i1 = bisect_right(self.imu_times, t_end + 1e-9)
        i0 = bisect_left(self.imu_times, t_end - self.imu_buffer_s - 1e-6, 0, i1)
        while i0 < i1 and t_end - self.imu_times[i0] > self.imu_buffer_s:
            i0 += 1                   # same edge rule as the original trimming
        times = np.array(self.imu_times[i0:i1])
        accels = np.array(self.imu_accels[i0:i1])
        omegas = np.array(self.imu_omegas[i0:i1])
        if len(times) >= 3:
            dt = np.median(np.diff(times))     # time between readings
            if dt > 0:
                fs = 1 / dt                    # readings per second
                accels = im.cfc_filter(accels, fs, self.accel_cfc)
                omegas = im.cfc_filter(omegas, fs, self.gyro_cfc)
        return times, accels, omegas

    def pressure_callback(self, msg):
        pressures = list(msg.pressure_kpa)
        if len(pressures) != len(self.positions):
            self.get_logger().warn(
                f'Got {len(pressures)} pressures, expected {len(self.positions)}',
                throttle_duration_sec=5.0)
            return

        # 1. which sensors are pressed, and how they group into separate hits
        active = im.active_sensors(pressures, self.threshold)
        groups = im.cluster_sensors(active, self.positions, self.cluster_radius)

        # pressure from hits only: take off each sensor's resting reading, which is
        # learned slowly while nothing is hitting the helmet
        p = np.array(pressures, dtype=float)
        if self.baseline is None:
            self.baseline = np.zeros(len(p))
        if len(groups) == 0:
            self.baseline = self.baseline + self.baseline_rate * (p - self.baseline)
        excess = np.maximum(p - self.baseline, 0.0)

        # 2. where each hit is centred, and an ID that stays the same over time
        centroids = []
        for group in groups:
            centroids.append(im.pressure_centroid(group, self.positions, pressures,
                                                  self.shell_axes, self.shell_center))
        ids = self.tracker.update(centroids)
        # every sensor belongs to the closest hit, so the quiet sensors around a hit
        # count toward its force and its location fit
        regions = im.split_sensors_by_impact(centroids, self.positions, self.shell_center)

        # 3. twist on the head right now, from the two newest gyro readings
        times, accels, omegas = self.filtered_imu()
        torque = np.zeros(3)
        if len(times) >= 2:
            torque = im.body_torque(omegas[-2], omegas[-1], times[-1] - times[-2],
                                    self.inertia)

        # 4. force on each hit
        impact_array = ImpactArray()
        impact_array.header.stamp = msg.header.stamp
        impact_array.header.frame_id = self.helmet_frame
        strongest_force = 0.0
        strongest_location = None
        frame_impacts = []      # for the per-hit summaries

        for k in range(len(groups)):
            group = groups[k]
            centroid = centroids[k]

            # push into the shell, from the pressure sensors around this hit
            # (not only the pressed ones: the quiet ones still carry part of the force)
            normal = im.impact_force(regions[k], excess, self.sensor_area)
            force = normal * im.inward_direction(centroid, self.shell_axes, self.shell_center)

            # sideways push, from the gyro twist (only possible with one hit at a
            # time, because the gyro feels the total twist from all hits)
            sideways = np.zeros(3)
            if len(groups) == 1:
                sideways = im.tangential_force(torque, centroid)
                force = force + sideways

            size = np.linalg.norm(force)
            if size > 0:
                direction = im.helmet_to_world(force / size, self.q_world_helmet)
            else:
                direction = np.zeros(3)

            impact = Impact()
            impact.id = ids[k]
            impact.location = Point(x=centroid[0], y=centroid[1], z=centroid[2])
            impact.direction = Vector3(x=direction[0], y=direction[1], z=direction[2])
            impact.magnitude_n = float(size)
            impact.normal_n = float(normal)
            impact.tangential_n = float(np.linalg.norm(sideways))
            impact.peak_pressure_kpa = float(max(pressures[s] for s in group))
            impact.sensor_ids = group
            impact_array.impacts.append(impact)

            frame_impacts.append({'id': ids[k], 'centroid': centroid, 'force': float(size),
                                  'region': regions[k]})

            # remember the strongest hit for the brain-pressure estimate
            if normal > strongest_force:
                strongest_force = normal
                strongest_location = centroid

        self.impact_pub.publish(impact_array)

        # Several pressed patches: one hit (e.g. between or below the sensors, where
        # the nearest sensors are far apart) or really several? If one smooth bump
        # explains every sensor, it is one hit.
        # The fit takes a few ms, so while the same sensors stay pressed (e.g. lying
        # on the ground) the last answer is reused.
        if self.location_fit and len(frame_impacts) > 1:
            strongest = max(frame_impacts, key=lambda f: f['force'])
            patches = tuple(tuple(g) for g in groups)
            if self.one_hit_cache[0] != patches:
                one = im.fit_location(list(range(len(self.positions))), self.positions,
                                      excess, strongest['centroid'], self.shell_center)
                one_dir = one[0] if one is not None and one[2] <= self.one_hit_misfit else None
                self.one_hit_cache = (patches, one_dir)
            one_dir = self.one_hit_cache[1]
            if one_dir is not None:
                point = im.project_to_shell(self.shell_center + one_dir, self.shell_axes,
                                            self.shell_center)
                frame_impacts = [{'id': strongest['id'],
                                  'ids': [f['id'] for f in frame_impacts],
                                  'centroid': point,
                                  'force': sum(f['force'] for f in frame_impacts),
                                  'region': list(range(len(self.positions)))}]

        # hits that have just ended: publish one location and one force for each
        finished = self.summaries.update(stamp_to_sec(msg.header.stamp), msg.header.stamp,
                                         frame_impacts, excess)
        for best in finished:
            self.publish_impact_summary(best)

        # 5. injury measures from the IMU history, once the IMU has reached this time stamp
        self.pending_severity.append((stamp_to_sec(msg.header.stamp), msg.header.stamp,
                                      len(groups), strongest_location))
        self.flush_severity()

    def flush_severity(self):
        # Publish /helmet/severity for each waiting pressure reading once the IMU has caught up
        # with it (or it has waited imu_wait_s of pressure readings), oldest first.
        while self.pending_severity:
            t_p, stamp, num_impacts, strongest_location = self.pending_severity[0]
            imu_behind = bool(self.imu_times) and self.imu_times[-1] < t_p
            waited_too_long = self.pending_severity[-1][0] - t_p >= self.imu_wait_s
            if imu_behind and not waited_too_long:
                return                # the IMU for this moment hasn't arrived yet
            self.pending_severity.pop(0)
            self.publish_severity(t_p, stamp, num_impacts, strongest_location)

    def publish_severity(self, t_p, stamp, num_impacts, strongest_location):
        times, accels, omegas = self.filtered_imu(t_p)
        severity = ImpactSeverity()
        severity.header.stamp = stamp
        severity.header.frame_id = self.helmet_frame
        severity.num_impacts = num_impacts

        peak_g = rot = hic15 = si = bric_value = icp = 0.0
        if len(times) > 0:
            accels_g = np.linalg.norm(accels, axis=1) / im.G   # size of each accel, in g
            peak = int(np.argmax(accels_g))
            peak_g = accels_g[peak]
            hic15 = im.hic(times, accels_g, self.hic_window)
            si = im.severity_index(times, accels_g)
            rot = im.peak_rot_accel(times, omegas)
            bric_value = im.bric(np.max(np.abs(omegas), axis=0))
            icp = im.icp_coup_kpa(accels[peak], self.head_axes, self.brain_density,
                                  strongest_location)

        severity.peak_linear_g = float(peak_g)
        severity.peak_rot_accel_rad_s2 = float(rot)
        severity.hic15 = float(hic15)
        severity.severity_index = float(si)
        severity.bric = float(bric_value)
        severity.icp_coup_kpa = float(icp)
        metrics = {'g': peak_g, 'rot': rot, 'hic': hic15, 'si': si,
                   'bric': bric_value, 'icp': icp}
        severity.severity_class = im.severity_class(metrics, self.thresholds)
        self.severity_pub.publish(severity)

    def publish_impact_summary(self, best):
        # One message pair per impact, from its strongest moment (team interface).
        direction = None
        if self.location_fit:
            result = im.fit_location(best['region'], self.positions, best['excess'],
                                     best['centroid'], self.shell_center)
            if result is not None:
                direction = result[0]
        if direction is None:      # fit off, too few sensors, or it failed
            direction = im.unit_vector(best['centroid'] - self.shell_center)

        location = PointStamped()
        location.header.stamp = best['stamp']
        location.header.frame_id = self.helmet_frame
        location.point = Point(x=float(direction[0]), y=float(direction[1]),
                               z=float(direction[2]))
        self.location_pub.publish(location)

        force = Vector3Stamped()
        force.header = location.header
        force.vector.x = best['force']
        self.force_pub.publish(force)

        azimuth = np.degrees(np.arctan2(direction[1], direction[0]))
        elevation = np.degrees(np.arcsin(np.clip(direction[2], -1.0, 1.0)))
        self.get_logger().info(
            f'impact: azimuth {azimuth:.0f} deg, elevation {elevation:.0f} deg, '
            f'peak force {best["force"]:.0f} N')


def main(args=None):
    rclpy.init(args=args)
    impact_node = ImpactEstimator()
    # EventsExecutor has much less overhead per callback than the default executor, which
    # is what keeps up with 1 kHz pressure + 1 kHz IMU in Python. Fall back if unavailable.
    try:
        from rclpy.experimental import EventsExecutor
        executor = EventsExecutor()
    except ImportError:
        impact_node.get_logger().warn('EventsExecutor unavailable; using the default executor')
        executor = rclpy.executors.SingleThreadedExecutor()
    executor.add_node(impact_node)
    try:
        executor.spin()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    except RuntimeError:
        # rclpy's EventsExecutor raises this when Ctrl-C shuts ROS down mid-spin;
        # only a real error if ROS is still running
        if rclpy.ok():
            raise
    finally:
        executor.remove_node(impact_node)
        impact_node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
