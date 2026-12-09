# Interface contract

Agreed at the Nov 19 team sync and updated since. Every row is implemented except the one marked
**proposal** (Mike's dead-reckoning output, in progress). The black-box logger records any message
type, so if your type differs, nothing breaks. The detector's optional `/ekf/linear_accel` input
expects `geometry_msgs/Vector3Stamped`.

## Conventions (the open questions from the plan, with recommended answers)

| Question | Recommendation | Why |
|---|---|---|
| Units | **SI on every topic** (m/s², rad/s, T, N). Metrics are in **g** inside the detector only. | REP-103 / `sensor_msgs/Imu` convention; `imu_filter_madgwick`, `robot_localization` etc. work unchanged. |
| Accelerometer meaning | **Specific force** (gravity included): +9.81 on z when upright and still. | That is what a real IMU reports; the EKF removes gravity. |
| Body frame | **Head frame FLU**: x forward (nose), y left, z up, origin at head CG. IMU frame `helmet_imu` is aligned with it (offset = lever arm, published on `/tf_static`). | REP-103. BrIC axes then line up with anatomical x/y/z. |
| World frame | **ENU** (`world`), z up, ground at z = 0. | REP-103. |
| Quaternion | ROS order (x, y, z, w), rotates head → world. | Standard. |
| Rate | **1 kHz** IMU, high-g, FSR; **100 Hz** magnetometer; truth 1 kHz in bags (100 Hz live). | 1 kHz is the floor for HIC; mag is slow on real parts. |
| Timestamps | **header.stamp = sample time** (sim time). Nodes use header stamps, never arrival time. Run with `use_sim_time:=true`; the sim publishes `/clock`. | Topics arrive out of order under load; stamps keep everything consistent. |
| FSR | **Maggie's layout**: 13 sensors, Fibonacci lattice (`lattice_n` 15, rim at −45° so the back of the neck is covered, 0.12 m shell), IDs and order exactly as `helmet_impact/config/sensor_layout.yaml`. Force in N on `/fsr/array`, pressure in kPa (force ÷ sensor area) on `/helmet/pressure`. The layout is also latched on `/fsr/layout`. | One layout for everyone; a test fails if the sim and her node ever disagree. Change `lattice_n` / `min_elevation_deg` / `shell_semi_axes_m` in both places together. |

## Topics

| Topic | Type | Rate | Publisher | Notes |
|---|---|---|---|---|
| `/imu/data_raw` | `sensor_msgs/Imu` | 1 kHz | helmet_sim | accel ±16 g, gyro ±4000 dps; `orientation_covariance[0] = -1` |
| `/imu/high_g` | `sensor_msgs/Imu` | 1 kHz | helmet_sim | accel only, ±200 g; angular_velocity_covariance[0] = -1 |
| `/imu/mag` | `sensor_msgs/MagneticField` | 100 Hz | helmet_sim | tesla; hard/soft-iron distortion included |
| `/fsr/array` | `helmet_msgs/FsrArray` | 1 kHz | helmet_sim | `force[13]`, N, sensor-ID order |
| `/fsr/layout` | `helmet_msgs/FsrLayout` | latched | helmet_sim | names, az/el, unit positions, shell radius |
| `/helmet/pressure` | `helmet_msgs/PressureArray` | 1 kHz | helmet_sim | **for Maggie's node**: `pressure_kpa[13]`, sensor-ID order |
| `/helmet/imu` | `sensor_msgs/Imu` | 1 kHz | **helmet_imu_bridge** (with `ekf:=true`, the default) or helmet_sim | **for Maggie's node**: accel + gyro + orientation. With the bridge: orientation from Mack's `/ekf/orientation` (slerp to each stamp); accel switches to `/imu/high_g` on samples where the ±16 g part clips. Without the EKF: the sim publishes it with ground-truth orientation |
| `/sim/helmet_pressure` | `helmet_msgs/PressureArray` | 1 kHz | helmet_sim | raw pressure when the bridge runs; the bridge republishes it as `/helmet/pressure` right after the matching IMU sample |
| `/ground_truth/state` | `helmet_msgs/GroundTruth` | 1 kHz bag / 100 Hz live | helmet_sim | orientation, position, velocity, linear accel (world + head), ω, α, **true gyro bias**, worn, phase |
| `/ground_truth/pose` | `geometry_msgs/PoseStamped` | same | helmet_sim | for RViz; `/tf` world→head at 50 Hz |
| `/sim/labels` | `helmet_msgs/ImpactLabelArray` | latched | helmet_sim | true impacts: time, peak g, HIC15, BrIC, severity, location, should_detect |
| `/sim/scenario` | `std_msgs/String` (JSON) | latched | helmet_sim | fully resolved scenario + true sensor biases |
| `/ekf/orientation` | `geometry_msgs/QuaternionStamped` | 100 Hz | Mack (`helmet_ekf`) | world ← head; yaw relative to the start heading (no magnetometer) |
| `/ekf/linear_accel` | `geometry_msgs/Vector3Stamped` | 100 Hz | Mack (`helmet_ekf`) | head frame, m/s², gravity removed (clips with the ±16 g accel during impacts) |
| `/ekf/imu` | `sensor_msgs/Imu` | 100 Hz | Mack (`helmet_ekf`) | orientation + covariance (local error), bias-corrected gyro, calibrated accel |
| `/ekf/gyro_bias` | `geometry_msgs/Vector3Stamped` | 100 Hz | Mack (`helmet_ekf`) | estimated gyro bias, rad/s |
| `/ekf/accel_gated` | `std_msgs/Bool` | on change | Mack (`helmet_ekf`) | true while the accel update is skipped (impact, free fall, braking); recorded by the logger |
| `/impact/location` | `geometry_msgs/PointStamped` | per impact | Maggie (`helmet_impact`) | unit vector on the shell, head frame |
| `/impact/force` | `geometry_msgs/Vector3Stamped` | per impact | Maggie (`helmet_impact`) | x = peak force magnitude, N |
| `/head_motion/metrics` | `std_msgs/String` JSON | per impact | Mike (`helmet_dead_reckoning`), else the team_stubs placeholder | head motion over the 2 s after each impact; format in "Dead reckoning contract" below |
| `/impact/trigger` | `helmet_msgs/ImpactEvent` (stage 0) | per event | impact_detector | ~50 ms after the first pulse (low latency) |
| `/impact/event` | `helmet_msgs/ImpactEvent` (stage 1) | per event | impact_detector | after the 2 s post window; all metrics |
| `/impact/event_json` | `std_msgs/String` | per event | impact_detector | both stages, full detail incl. per-hit metrics |
| `/alert/ems` | `helmet_msgs/EmsAlert` | per alert | ems_alert | PENDING / CANCELLED / DISPATCHED (stub) |
| `/alert/cancel` | `std_srvs/Trigger` (service) | — | ems_alert | rider's "I'm OK" |
| `/blackbox/saved` | `std_msgs/String` | per log | black_box_logger | path of the crash-log folder |

## Dead reckoning contract (`/head_motion/metrics`)

**Package and node.** `helmet_ws/src/helmet_dead_reckoning/`, an ament_python package whose
`setup.py` has the console script `dead_reckoning_node`. When that package is built,
`full_system.launch.py` / `demo.launch.py` start it automatically (`motion:=true`, the default)
and switch the team_stubs placeholder off, so only one node publishes the topic. `motion:=false`
runs the placeholder instead.

**Inputs** (what the node uses).
* `/impact/event_json` (`std_msgs/String`, JSON): acts only on `"stage": "final"` with
  `"rejected": false`; uses `event_id`, `t_onset` and `t_end` (s, sim time).
* `/imu/data_raw` and `/imu/high_g` (1 kHz, `sensor_msgs/Imu`): the specific force, with the
  ±200 g channel swapped in where the ±16 g IMU clips, and the gyro. `/ekf/orientation`
  (100 Hz) rotates it into the world frame. (`/ekf/linear_accel` is not used: it is in the head
  frame and clips during the hit.) Reliable QoS, depth 5000, `use_sim_time:=true`, header stamps.

**Timing.** Window `[t_onset, t_end + 2.0]`, so a merged event with several hits is covered to
2 s after its last hit. The final event arrives at about the end of that window; the node buffers
15 s all the time, publishes as soon as every topic has reached the window end, and waits up to
5 s (`max_wait_s`) for late data. If data are still missing then, it uses the shorter window and
sets `window_complete: false`. The black-box logger writes the crash log 1 s after the final event
(longer while topics lag) and keeps the latest `/head_motion/metrics` received by then.

**Method.** World acceleration = R(q)·f − g. If the head is still at the end of the window
(every 0.3 s sample: |gyro| < 0.3 rad/s and |world accel| < 0.15 g; true after crashes and falls,
where the rider ends up on the ground), velocity is integrated **backwards** from v = 0 at the end,
after removing the small constant offset measured while still. No riding speed is needed, and the
head's speed at the moment of impact comes out of it. Otherwise (still moving, e.g. a hit while
riding on) there is no starting speed without GPS: `displacement_m` is `null` and the motion
relative to "carrying on as before the hit" is published as `displacement_relative_to_pre_impact_m`.

**Output.** One `std_msgs/String` per impact; the JSON object:

| Field | Type | Meaning |
|---|---|---|
| `event_id` | int | copied from the event (links it to the crash log) |
| `window_s` | [t0, t1] | the window used, sim time, s |
| `displacement_m` | [x, y, z] or null | head position change over the window, world frame, m; null if still moving at the end |
| `net_rotation_deg` | float | angle between start and end orientation |
| `total_rotation_deg` | float | all rotation along the way (integral of \|gyro\|) |
| `final_orientation` | [w, x, y, z] | world ← head at the end of the window |
| `peak_speed_mps` | float | highest head speed in the window |
| `impact_speed_mps` | float | head speed just before contact (only when still at the end) |
| `equivalent_fall_height_m` | float | v²/2g for that speed |
| `head_drop_m` | float or null | −displacement z |
| `velocity_reference` | string | `still_at_end` or `relative_to_pre_impact` |
| `still_at_end`, `window_complete` | bool | see above |
| `high_g_samples`, `samples` | int | samples taken from `/imu/high_g`, samples used |
| `source` | string | `"helmet_dead_reckoning"` |

World frame = the EKF's: z up, yaw relative to the rider's heading when the EKF started (no
magnetometer). The logger stores the whole JSON under
`summary.json → context.team["/head_motion/metrics"]`, and `report.md` shows it as a "Head motion"
table. Accuracy against ground truth: `helmet_ws/results_mike/` (run
`python3 src/helmet_dead_reckoning/tools/evaluate_dead_reckoning.py --seeds 20 --out results_mike`
from `helmet_ws/`). `motion:=false` runs the ground-truth placeholder in `team_stubs` instead.

## What each teammate can use right now

* **Mack (EKF):** `/imu/data_raw` + `/imu/mag`; compare against `/ground_truth/state.orientation`
  and `.gyro_bias` (the true random-walk bias). The mag has hard-iron offsets, and the true
  values are in `/sim/scenario` → `sensor_meta`.
* **Maggie (localization):** `/fsr/array` + `/fsr/layout`; each true contact point is in
  `/sim/labels` (`location`, `azimuth_deg`, `elevation_deg`, `contact_force_n`). The force
  spread is Gaussian with σ = 25° and normalised, so the sum of the array equals the contact force.
* **Mike (dead reckoning):** `/ground_truth/state.position/velocity` at 1 kHz in the bags. Crash
  runs end lying still on the ground, so post-impact displacement has a clean reference.
* Datasets for everyone: `ros2 run helmet_sim generate --all --seeds 0 1 2 --out data --csv --mat`.

## Decisions and open items

1. Types: `/ekf/*`, `/impact/location` and `/impact/force` are final as listed above.
   `/head_motion/metrics` is a JSON string in the format above, published by Mike's
   `helmet_dead_reckoning` (the placeholder only runs with `motion:=false` or without the package).
2. `/ekf/linear_accel` is in m/s², like everything else.
3. FSR spread: normalised (sum = contact force).
4. Helmet mass: 1.4 kg everywhere (the sim's `helmet_mass_kg`); `helmet_impact` scales its
   `helmet_inertia_factor` to it (1.92).
5. Is the IMU at the head CG? If not, set `imu_lever_arm_m` in the sim *and* the detector, which
   then does the rigid-body transfer (see the lever-arm sweep in `README_adhi.md`).
