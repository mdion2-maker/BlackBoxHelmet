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
- **Pressure sensors:** Maggie's Fibonacci layout, 10 sensors, 0.12 m shell centred on the head, rim at −20°. A test fails if the sim and Maggie's node ever disagree.
- **Hard hits over 16 g:** `/imu/high_g` (±200 g). `/helmet/imu` already switches to the high-g reading when the normal IMU clips.
- **Drop tests:** no physical drops. The sim's drop scenario replaces them.

---

## Team: needs to be agreed

1. **Topic types for Mack, Maggie and Michael:** confirm or change Adhi's proposals in `INTERFACES.md` (for example `/impact/location` and `/impact/force` for Maggie, `/head_motion/metrics` for Michael). Maggie currently publishes `/helmet/impacts` (`ImpactArray`).
2. **Who calculates severity?** Adhi's detector and Maggie's `/helmet/severity` both calculate peak g, HIC, GSI and BrIC. Keep one, or keep Maggie's as a cross-check?
3. **Severity limits:** Adhi uses severe = HIC ≥ 700 or BrIC ≥ 1.0, and moderate = HIC ≥ 235, BrIC ≥ 0.5, ≥ 82 g or ≥ 5900 rad/s². Maggie uses Greenwald 2008 limits and severe HIC = 1000. Pick one set.
4. **Gyro filter:** Adhi filters the gyro with CFC 180 before BrIC. Maggie's gyro filter is off. Use the same one.
5. **Orientation:** `/helmet/imu` uses the true orientation for now. Switch to Mack's `/ekf/orientation` once it's ready?
6. **Michael's part:**
   - Which topic and format does Michael publish (head rotation over time, jerk, body orientation at intervals)?
   - What intervals?
   - Does he use Mack's orientation?
   - Who reports head rotation? Maggie and Adhi already calculate peak rotation (rad/s²) and BrIC.
7. **Head and helmet model:** which head everyone uses (mass, inertia, size), and whether the helmet's mass and inertia are included. Maggie and Michael both need these.
8. **ROS domain ID.**
9. **Repo:** don't commit `build/`, `install/` or `log/`. They're still in git.

---

## Answered by Adhi

Full answers in `helmet_ws/README_adhi.md`.

1. **Pressure when worn:** about 0.1 kPa per sensor, well below the 20 kPa contact threshold. A 13 g hit reads about 27 kPa.
2. **IMU orientation:** yes, on `/helmet/imu` (true orientation until Mack's EKF is ready).
3. **PressureArray:** yes, on `/helmet/pressure`: 10 values in kPa, in sensor-ID order.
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
