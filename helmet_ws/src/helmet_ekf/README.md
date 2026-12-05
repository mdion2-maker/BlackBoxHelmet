# helmet_ekf — head-orientation error-state EKF

Estimates the rider's head orientation from the helmet IMU and publishes it, with gravity-removed
acceleration, for the detector, black-box logger and head-motion analysis.

| Piece | What it does |
|---|---|
| Predict (every gyro sample, 1 kHz) | integrate bias-corrected gyro: `q ← q ⊗ Exp((ω − b)Δt)`; `P ← F P Fᵀ + Q` |
| Accel update (100 Hz) | gravity direction corrects roll, pitch **and** the gyro bias (through P's cross terms) |
| Impact gate | skip the accel update when `| |a| − 1 g | > 0.1 g` (impacts, free fall, braking, sliding) |
| Set-down calibration | pre-ride: helmet crown-down, then spun 180°: cancels surface tilt, gives accel + gyro bias |

State: nominal `q` (head → world, ENU) and gyro bias `b`; error state `[δθ, δb]` (6), local
perturbation `q_true = q ⊗ Exp(δθ)`. No magnetometer yet, so **world yaw = the heading when the
filter initialised**; roll/pitch are absolute.

## Layout

```
helmet_ekf/quat.py          quaternion helpers ([w, x, y, z]; ROS order converted at the node)
helmet_ekf/ekf.py           the filter math (pure numpy) + EkfRunner (sample-by-sample driver)
helmet_ekf/calibration.py   set-down calibration (+ a sim-only generator of set-down readings)
helmet_ekf/ekf_node.py      ROS 2 node: thin wrapper around EkfRunner
config/ekf.yaml             tuning + calibration parameters
launch/ekf.launch.py
tools/evaluate_ekf.py       offline evaluation vs sim ground truth (report figures)
test/test_ekf.py            unit tests (no ROS, no sim)
```

The node and the evaluation tool run the **same** `EkfRunner`, so offline results carry over.

## Topics

| Topic | Type | Notes |
|---|---|---|
| sub `/imu/data_raw` | `sensor_msgs/Imu` | gyro + accel, 1 kHz, head frame |
| sub `/sim/scenario` | `std_msgs/String` | only with `sim_calibration:=true` |
| `/ekf/orientation` | `geometry_msgs/QuaternionStamped` | world ← head, `frame_id: world`, 100 Hz |
| `/ekf/linear_accel` | `geometry_msgs/Vector3Stamped` | head frame, m/s², gravity removed |
| `/ekf/imu` | `sensor_msgs/Imu` | orientation + covariance (local error), bias-corrected gyro, calibrated accel |
| `/ekf/gyro_bias` | `geometry_msgs/Vector3Stamped` | rad/s |
| `/ekf/accel_gated` | `std_msgs/Bool` | published on change |

## Use

```bash
# unit tests (no ROS needed)
python3 -m pytest helmet_ws/src/helmet_ekf/test

# offline evaluation vs ground truth (no ROS needed)
python3 helmet_ws/src/helmet_ekf/tools/evaluate_ekf.py --scenario motorcycle_crash --seed 3
python3 helmet_ws/src/helmet_ekf/tools/evaluate_ekf.py --scenario idle --duration 60 --save results_mack/idle

# ROS
colcon build --packages-select helmet_ekf && source install/setup.bash
ros2 launch helmet_ekf ekf.launch.py
```

### Running inside the full system

`team_stubs` also publishes `/ekf/orientation` and `/ekf/linear_accel` (ground truth + noise), so
its EKF part has to be off when this node runs. `full_system.launch.py` doesn't expose that switch
yet. Suggested change (Adhi's file — agree as a team before editing):

```python
# 1. add ("ekf", "false") to the DeclareLaunchArgument list
# 2. in the stubs Node parameters:
stub_ekf = ParameterValue(PythonExpression(["'", LC("ekf"), "'.lower() != 'true'"]), value_type=bool)
parameters=[{"use_sim_time": True, "enable_localization": stub_loc, "enable_ekf": stub_ekf}]
# 3. include the EKF launch, like Maggie's:
ekf_launch = str(Path(get_package_share_directory("helmet_ekf")) / "launch" / "ekf.launch.py")
actions.append(IncludeLaunchDescription(PythonLaunchDescriptionSource(ekf_launch),
                                        condition=IfCondition(LC("ekf"))))
```

Then `ros2 launch impact_detection full_system.launch.py scenario:=motorcycle_crash ekf:=true`.
To have the detector consume the EKF output, set its `use_ekf_linear_accel` parameter to true.

## Results (offline, seed 0, set-down calibration, gate 0.1 g)

| Scenario | Dead reckoning tilt max | EKF no gate tilt max | **EKF gated** tilt max |
|---|---|---|---|
| motorcycle_crash | 2.8° | 46.1° | **1.2°** |
| single_high_hit | 1.0° | 12.6° | **1.7°** |
| fall_from_height_worn | 1.7° | 11.1° | **0.9°** |
| idle, 60 s (roll/pitch RMS) | — | — | **0.39° / 0.55°**, 99–100% inside ±3σ |

## Known limitations

- **Yaw** drifts at gyro-bias rate (no magnetometer); yaw is relative to the starting heading.
- **Norm gate is blind to sideways acceleration**: `|a|` barely changes but its direction tilts
  (walking start-up transient: 24° tilt spike). Fix: innovation (χ²) gating on `yᵀS⁻¹y`.
- **Consistency during crashes**: the gyro's 0.5 % scale error isn't modelled, so at tumble rates
  (up to ~28 rad/s) the error can exceed ±3σ; inflating Q while gated would cover it.
- **Accel saturation**: the low-g accelerometer clips at ±16 g, so `/ekf/linear_accel` saturates
  during impacts (the detector uses `/imu/high_g` for peaks).
- **Accel bias** is calibrated, not estimated; between calibrations it's assumed constant.
