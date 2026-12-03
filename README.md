# BlackBoxHelmet

## How to contribute

1. Add your files, and note whose part they are.
2. Add any notes the rest of the team needs to know.

---

## Team: needs to be agreed

1. **Topic names:** what each data channel is called.
2. **Units:** m/s² or g? (Maggie's node expects m/s², rad/s and kPa.)
3. **Axes:** is x forward, y left, z up, with the origin at the head's centre of gravity?
4. **World frame:** is it z-up, and is it called `world`?
5. **Who calculates severity?** Adhi's detector and Maggie's `ImpactSeverity` both calculate peak g, HIC, GSI and BrIC. Keep one, or keep both as a cross-check?
6. **"Severe" limit:** HIC 700 (Adhi) or 1000 (Maggie)?
7. **Orientation and gravity:** should Maggie use Mack's filtered orientation and gravity-free acceleration instead of the raw IMU?
8. **Hard hits over 16 g:** what is the high-g sensor's topic, and who reads it?
9. **Shared messages:** who owns the shared message package (`helmet_msgs`)? Which messages does the crash report need, for example Maggie's `ImpactArray`?
10. **Clock:** are timestamps sim time (`use_sim_time`) or wall-clock time?
11. **ROS 2 version and domain ID.**
12. **Head and helmet model:** which head everyone uses (mass, inertia, size), and whether the helmet's mass and inertia are modelled. Maggie and Mike both need these.
13. **Helmet shape:** shell size (front-back, side, up), where the shell centre sits relative to the head centre, and where the bottom edge is.
14. **Repo:** put every package in `helmet_ws/src`, and don't commit `build/`, `install/` or `log/`.

---

## Adhi: Maggie needs to know...

1. **What do the pressure sensors read when someone is wearing the helmet (kPa)?** It needs to stay below Maggie's 20 kPa contact threshold.
2. **Can you fill in the orientation in the IMU message?** (Send `0, 0, 0, 1` if you're not simulating it.)
3. Will you publish pressure as Maggie's `helmet_msgs/PressureArray` message, with 10 values in sensor-ID order?
4. Is each pressure sensor a single point or a patch, and how big is the patch?
5. How noisy are the pressure readings?
6. Where is the IMU on the head?
7. Do the true values include the contact point and force for each hit, so Maggie can check her location and force results?
8. In the "several hits close together" scenario, how far apart are the hits in time and in distance?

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
