# BlackBoxHelmet

## How to contribute

1. Add your files, and note whose part they are.
2. Add any notes the rest of the team needs to know.

---

## Decided

Proposed by Adhi in `helmet_ws/docs/INTERFACES.md`. Shout if you disagree.

- **ROS 2 Jazzy.** Every part is its own node.
- **Units:** SI on every topic (m/s², rad/s, N, kPa). The detector uses g only internally.
- **Head frame:** x forward, y left, z up, origin at the head's centre of gravity. **World frame:** `world`, z up.
- **Accelerometer:** includes gravity.
- **Rate:** 1000 samples per second (IMU, high-g, pressure). The magnetometer runs at 100 Hz.
- **Clock:** sim time (`use_sim_time:=true`). Nodes use the header timestamps, not arrival time.
- **QoS:** reliable, deep queue (depth 5000) on the 1 kHz sensor topics.
- **Pressure sensors:** Maggie's Fibonacci layout, 13 sensors, 0.12 m shell centred on the head, rim at −45° (below ear level, so the back of the neck is covered). A test fails if the sim and Maggie's node ever disagree.
- **Hard hits over 16 g:** `/imu/high_g` (±200 g). `/helmet/imu` already switches to the high-g reading when the normal IMU clips.
- **Drop tests:** no physical drops. The sim's drop scenario replaces them.
- **Maggie's outputs (Adhi's proposal):** `/impact/location` (`PointStamped`, unit vector from the head centre toward the hit, head frame) and `/impact/force` (`Vector3Stamped`, `x` = peak force in N), once per hit. Run `team_stubs` with `enable_localization:=false` when Maggie's node is running, or both will publish these topics.
- **Gyro filter:** CFC 180 for everyone (Adhi's choice).
- **Dropped helmet / not worn:** Adhi's detector decides. Maggie's node reports every contact.
- **Brain pressure (ICP):** keep Maggie's estimate.

---

## Team: needs to be agreed

1. **Topic types for Mack and Michael:** confirm or change Adhi's proposals in `INTERFACES.md` (`/ekf/orientation`, `/ekf/linear_accel`, `/head_motion/metrics`).
2. **Who calculates severity?** *(on hold)* Adhi's detector and Maggie's `/helmet/severity` both calculate peak g, HIC, GSI and BrIC. Keep one, or keep Maggie's as a cross-check?
3. **Severity limits:** *(on hold)* Adhi uses severe = HIC ≥ 700 or BrIC ≥ 1.0, and moderate = HIC ≥ 235, BrIC ≥ 0.5, ≥ 82 g or ≥ 5900 rad/s². Maggie uses Greenwald 2008 limits and severe HIC = 1000. Pick one set.
4. **Orientation:** Mack's EKF is merged (`helmet_ekf`). Maggie's node can now use it with `orientation_topic:=/ekf/orientation` (tested live). Make that the default once `full_system.launch.py` runs the EKF (see 9)?
5. **Michael's part:**
   - Which topic and format does Michael publish (head rotation over time, jerk, body orientation at intervals)?
   - What intervals?
   - Does he use Mack's orientation?
   - Who reports head rotation? Maggie and Adhi already calculate peak rotation (rad/s²) and BrIC.
6. **Head and helmet model:** Maggie is keeping her current one: 4.32 kg adult male head (Yoganandan 2009) × 2.2 for the helmet (Funk 2018), ANSUR II head sizes. Michael and Adhi (sim: 4.5 kg head, 1.4 kg helmet): use the same?
7. **ROS domain ID.**
8. **Repo:** don't commit `build/`, `install/` or `log/`. Maggie has removed hers from git; they also need adding to `.gitignore` (Adhi's file).
9. **Run Mack's EKF in the full system:** `full_system.launch.py` doesn't start `helmet_ekf` yet, and `team_stubs` still publishes `/ekf/*`. Mack's README has the change (an `ekf:=` switch, like `maggie:=`).

---

## Answered by Adhi

Full answers in `helmet_ws/README_adhi.md`.

1. **Pressure when worn:** about 0.1 kPa per sensor, well below the 20 kPa contact threshold. A 13 g hit reads about 27 kPa.
2. **IMU orientation:** yes, on `/helmet/imu` (true orientation until Mack's EKF is ready).
3. **PressureArray:** yes, on `/helmet/pressure`: one value per sensor (now 13) in kPa, in sensor-ID order.
4. **Point or patch:** each reading = force on that sensor's share of the shell ÷ its area. The hit force is spread as a Gaussian (σ = 25°) that adds up to the true force.
5. **Pressure noise:** 3 % + 0.05 N per sensor.
6. **IMU position:** at the head's centre of gravity.
7. **True values:** contact point, direction and force for each hit are in `/sim/labels` and `labels.json`.
8. **Repeated hits:** 2–4 hits 0.08–1.0 s apart at random places, then one more 7–8 s later.

**Adhi asks Maggie:** should the pressure spread be "normalised" (adds up to the hit force, current) or "local pressure"? *Maggie's force = sum of pressure × area, so normalised (current) fits.*

---

## Maggie's notes

- `helmet_impact` now uses reliable QoS (depth 5000), the `EventsExecutor`, and a `use_sim_time` launch argument (default true).
- HIC, GSI and peak rotation are now calculated 80× faster, with the same results. Before, the node took about 8 ms per reading at 1000 readings per second and fell behind.
- Live test against the sim: crash HIC 733 vs 793 true, 491 vs 503 true. Single hard hit: 120 vs 140 true.
- The CFC 1000 accelerometer filter needs readings faster than about 4.2 kHz, so it is skipped at 1 kHz.
- **New outputs:** `/impact/location` and `/impact/force`, once per hit, at the hit's strongest moment.
- **More precise location:** fits a smooth pressure bump to every sensor near the hit (least squares) instead of averaging the pressed ones. If several patches are pressed but one bump explains them, they count as one hit (for example a hit between or below sensors).
- **Force:** uses every sensor around the hit, minus the resting head pressure, not just the ones over 20 kPa.
- **Sensor grouping:** sensors up to 0.127 m apart count as one hit (was 0.111 m, which split single hits in two).
- **Orientation from Mack's EKF (optional):** `orientation_topic:=/ekf/orientation` takes the orientation from the EKF. Acceleration still comes from `/helmet/imu`, because it switches to the ±200 g reading when the normal IMU clips and `/ekf/imu` doesn't. Default `''` = orientation from `/helmet/imu`, as before.
- **Tests:** `python3 -m pytest helmet_ws/src/helmet_impact/test/test_impact_math.py` now runs from any folder without a colcon build.
- **Evaluation:** `src/helmet_impact/tools/evaluate_impact.py` runs the node on the sim's scenarios and writes error tables and plots to `helmet_ws/results_maggie/`.

---

## Adhi: what you need to know

**Changes to your files** (small, so everything keeps working with Maggie's node; check before you push):
1. **Sensors moved to below ear level.** The rim is now −45° (was −20°), so there are **13 sensors** (was 10) and the back of the neck is covered. The top 10 haven't moved. In `helmet_sim/sensor_models.py`, `FsrConfig.min_elevation_deg` is now −45.
2. **Layout test reads Maggie's yaml.** `tests/test_sensor_models.py` now takes `lattice_n`, `shell_semi_axes_m`, `shell_center_m` and `min_elevation_deg` from `helmet_impact/config/sensor_layout.yaml` instead of hard-coding them. All 99 of your tests pass.
3. **`full_system.launch.py`:** with `maggie:=true`, `team_stubs` now runs with `enable_localization:=false`. Before, the stub and Maggie's node both published `/impact/location` and `/impact/force`.
4. **`viz_node.py`:** the blue "Maggie impact" sphere now uses `/impact/location` (the fitted location). It falls back to the `/helmet/impacts` centroid if that topic is silent.
5. **`INTERFACES.md`:** updated to 13 sensors and `pressure_kpa[13]`.

**Things to redo or update on your side:**
- **Re-run your evaluation and sweeps** (`results_adhi/`) and the demo screenshot. They were made with 10 sensors.
- **Black-box report:** `summarize_impact_estimator` uses the per-reading centroid from `/helmet/impacts` (in metres). The per-hit `/impact/location` (unit vector) is more precise. Consider using it for "location" and "vs true location".
- **Random hit locations** in `engine.py` only go down to −20°, so none of your scenarios hit the back of the neck. Maggie's evaluation adds its own back-of-neck case. Consider extending `location: random` down to the −45° rim.
- **Gyro filter:** Maggie now uses CFC 180, the same as your detector.
- **Head model:** Maggie is keeping a 4.32 kg head (Yoganandan 2009) × 2.2 for the helmet (Funk 2018). Your sim uses a 4.5 kg head and a 1.4 kg helmet. Do you want to match?
- **Ctrl-C error:** `EventsExecutor` raises `RuntimeError: Unable to convert call argument '0'` when the nodes are stopped. It's harmless, but your `ros_util.spin` prints it for every node. Maggie's node now ignores it if ROS is already shut down.

**Questions for Adhi:**
1. HIC reads about 15 % low on a single hard hit (120 vs 140). Is that from sampling at 1 kHz, or something else?
2. Can the true values split each hit into the push into the shell and the sideways (friction) force, so Maggie can check her tangential force?
3. The sim's head frame is `head` and Maggie's node uses `helmet_link`. Should they be the same name?

**Adhi's answers** (details in `helmet_ws/README_adhi.md`):
1. It's the 1 kHz sampling. On noise-free pulses sampled like the sim: 4 ms −22 to −25 %, 6 ms −10 to −14 %, 10 ms −4 %. A ~5–6 ms hard hit losing 15 % fits. At 2 kHz a 6 ms pulse is −3 %.
2. Yes, done: labels now have `contact_normal_force_n` (into the shell) and `contact_tangential_force_n` (sliding), in `/sim/labels` and `labels.json`.
3. Keep both. `head` is the sim's true pose and `helmet_link` is your node's estimate. Both are children of `world`, so there's no TF clash, and RViz can show truth and estimate together.

**Done from Maggie's list (Adhi):** hits now reach the −45° rim; sim head mass = 4.32 kg (helmet stays 1.4 kg, motorcycle); crash report uses `/impact/location` + `/impact/force`; Ctrl-C error silenced; evaluation, sweeps and demo screenshot re-run with 13 sensors.

**Adhi → Maggie:** your `/impact/location` and `/impact/force` match the truth very well live (0–1°, within 3 %). But `/helmet/severity` HIC reads ~0 on some hits you located correctly (61 g hit: 0.24 vs 137). Likely the IMU samples for that moment arrive after the pressure sample, so the pulse isn't in your IMU buffer yet; compute metrics only once the IMU buffer has passed the hit's end. Details in `helmet_ws/README_adhi.md`.

---

## Adhi's part: simulator, impact detection, black box, EMS stub

| Path | What it is |
|---|---|
| `helmet_ws/src/helmet_sim/` | Simulator: ground truth, IMU / high-g / mag / FSR sensor models, 16 scenarios, bag/CSV/MAT export |
| `helmet_ws/src/impact_detection/` | Impact detector, HIC15 / GSI / BrIC, severity, false-impact rejection, black-box logger, EMS alert stub |
| `helmet_ws/src/team_stubs/` | **Placeholder** EKF / localization / dead-reckoning nodes (ground-truth based) for integration testing; to be replaced by the real nodes |
| `helmet_ws/src/helmet_msgs/` | Shared package: Adhi's messages added (`FsrArray`, `FsrLayout`, `GroundTruth`, `ImpactLabel(Array)`, `ImpactEvent`, `EmsAlert`) alongside Maggie's, which are unchanged |
| `helmet_ws/src/tools/`, `helmet_ws/src/tests/` | Batch evaluation, sweeps, bag_to_csv, MATLAB loader; 98 pytest tests |
| `helmet_ws/docs/INTERFACES.md` | Proposed topics, units and frames |
| `helmet_ws/README_adhi.md` | Full documentation, design notes and results |
| `helmet_ws/results_adhi/` | Evaluation report and parameter sweeps (plots) |

Quick data for everyone: `ros2 run helmet_sim generate --all --seeds 0 1 2 --out data --csv --mat`
