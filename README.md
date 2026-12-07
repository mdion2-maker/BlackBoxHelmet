# BlackBoxHelmet

## Open questions for the team

1. **EKF in the full system (Adhi, Mack):** add the `ekf:=` switch from `helmet_ekf/README.md` to `full_system.launch.py` and `demo.launch.py`, so `team_stubs` stops publishing `/ekf/*`?
2. **Orientation:** once 1 is done, run Maggie's node with `orientation_topic:=/ekf/orientation` by default?
3. **Michael's outputs:** which topic and message type, at what intervals, and does he use Mack's orientation?
4. **Severity (Adhi, Maggie):** keep one calculator or both? Which limits: Adhi's (severe HIC ≥ 700) or Greenwald 2008 (severe HIC 1000)?
5. **Helmet mass (Adhi, Maggie):** the sim uses a 1.4 kg helmet; Maggie uses head × 2.2. Match?
6. **ROS domain ID:** which one?
7. **`.gitignore` (Adhi):** add `build/`, `install/`, `log/`.
8. **Docs (Adhi, Mack):** mark `/ekf/*` as final in `INTERFACES.md` and add `/ekf/imu`, `/ekf/gyro_bias`, `/ekf/accel_gated`; add a `helmet_ekf` section to this README.
9. **Logger (Adhi):** also record `/ekf/accel_gated`?
10. **Mack:** fill in the maintainer email; commit `results_mack/` or drop the README reference.
11. **Tests (Adhi):** add `helmet_impact` and `helmet_ekf` to `src/tests/conftest.py`, so one `pytest` runs all 136 tests.

---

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
