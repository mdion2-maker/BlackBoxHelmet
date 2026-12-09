# BlackBoxHelmet

# BlackBoxHelmet

ROS 2 Jazzy smart-helmet black box: simulated helmet sensors, impact detection and severity,
impact location and force from the pressure sensors, head orientation (EKF), crash logging and
an EMS alert stub. Everything lives in the colcon workspace `helmet_ws/`.

## Build, run, test

One-time setup: keep ROS discovery on your own computer, so teammates' runs on the same network
(e.g. university Wi-Fi) never mix with yours:

```bash
echo 'export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST' >> ~/.bashrc
source ~/.bashrc && ros2 daemon stop      # restart discovery with the new setting
```

Then:

```bash
cd helmet_ws
source /opt/ros/jazzy/setup.bash
colcon build && source install/setup.bash        # build/, install/, log/ are not in git
ros2 launch impact_detection full_system.launch.py scenario:=motorcycle_crash
python3 -m pytest                                # all packages' tests (142), see pytest.ini
```

Without ROS sourced, `pytest` still runs the plain-Python tests and skips the ROS ones.
`colcon test` reports helmet_sim, impact_detection and team_stubs as failed only because their
tests live in `src/tests/` (run by `pytest`), not in each package.

## Packages

| Package | Owner | What it is |
|---|---|---|
| `helmet_sim` | Adhi | Simulator: ground truth, IMU / high-g / mag / FSR models, 16 scenarios, bag/CSV/MAT export |
| `impact_detection` | Adhi | Impact detector, HIC15 / GSI / BrIC severity, black-box logger, EMS stub, `helmet_imu_bridge` |
| `helmet_impact` | Maggie | Impact location (pressure-centroid + fit) and force (normal + tangential) from the 13 pressure sensors; HIC / SI / BrIC / brain pressure on `/helmet/severity`. Evaluation: `results_maggie/` |
| `helmet_ekf` | Mack | Error-state EKF for head orientation and gravity-removed accel; see `src/helmet_ekf/README.md` |
| `helmet_dead_reckoning` | Mike | Head motion over each impact: displacement, rotation, head speed at impact, on `/head_motion/metrics` (and in the crash report). Built from Mike's design and draft; evaluation: `results_mike/` |
| `helmet_msgs` | shared | Custom messages |
| `team_stubs` | Adhi | Placeholders for teammate nodes that aren't running; with every package built, none is used |

Topics, units and frames: `helmet_ws/docs/INTERFACES.md`.

## Decisions (Dec 8)

- **EKF in the full system:** done. `ekf:=true` is the default; the IMU bridge feeds Mack's
  orientation to `helmet_impact` (Adhi's commit `31bc2e0`).
- **Helmet mass:** 1.4 kg, the sim's value. `helmet_impact`'s `helmet_inertia_factor` is scaled
  from Funk 2018's 2.2 (1.83 kg helmets) to 1.92.
- **Logger:** also records `/ekf/accel_gated` (published on change: the logger doesn't wait for
  it and keeps the value in force at the start of each crash window).
- **`/ekf/*` interfaces:** final, all five topics listed in `INTERFACES.md`.
- **Build output:** `build/`, `install/`, `log/` removed from git and ignored.
- **Tests:** one `pytest` from `helmet_ws/` runs every package.
- **Severity:** both calculate it. **Adhi's detector is the official severity** (it also rejects
  drops, taps and glitches, merges repeated hits and uses the high-g sensor); **Maggie's
  `/helmet/severity` is the cross-check**, shown next to it in every crash report with an
  agree / DISAGREE flag. **Severe = HIC15 ≥ 700 or BrIC ≥ 1.0 for both**: 700 is the FMVSS 208
  limit for HIC15 (1000 is the older HIC36 limit) and is ~25–30 % AIS3+ risk on the NHTSA
  curves, versus ~45–50 % at 1000; a severe call starts a cancellable 15 s EMS countdown, so a
  lower limit costs little. Maggie's minor/moderate levels (Greenwald 2008) are unchanged.
- **ROS networking:** everything runs on one computer, so no shared domain ID:
  `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST` (setup above), default `ROS_DOMAIN_ID` 0. To connect
  machines later (e.g. real helmet hardware + laptop), remove it on both and pick one
  `ROS_DOMAIN_ID`.

## Still open

1. **Mike's dead reckoning** is in (`helmet_dead_reckoning`), finished from Mike's draft while his
   VM was down: method, output and accuracy in `helmet_ws/docs/INTERFACES.md` ("Dead reckoning
   contract") and `helmet_ws/results_mike/report.md`. Mike: please review it.
2. **Simulator (fixed Dec 9):** after landing, the head's rebound speed used to be set to zero
   with no matching acceleration, so integrating the IMU gave ~15 % more speed change than the
   true velocity. Lying on the ground is now a soft contact (critically damped, ~0.3 s), and true
   velocity = integral of true acceleration (`tests/test_sim_kinematics.py`). Only accelerometer
   samples after the final landing of falls and drops change: the 640-run detection evaluation is
   bit-identical, Maggie's inputs (pressure sensors, labels) are unchanged, and Mack's gated EKF
   is unchanged (fall, no-gate comparison: 11.1° → 12.1°). Tumble and slide keep the hard v_z
   clamp (making them bounce changed the EKF's crash results), so crash displacement truth is
   still slightly inconsistent.
3. **Mack:** maintainer email in `helmet_ekf/package.xml` and `setup.py` is still `TODO@`.

---

## Team notes

**Adhi's answers** (details in `helmet_ws/README_adhi.md`):
1. It's the 1 kHz sampling. On noise-free pulses sampled like the sim: 4 ms −22 to −25 %, 6 ms −10 to −14 %, 10 ms −4 %. A ~5–6 ms hard hit losing 15 % fits. At 2 kHz a 6 ms pulse is −3 %.
2. Yes, done: labels now have `contact_normal_force_n` (into the shell) and `contact_tangential_force_n` (sliding), in `/sim/labels` and `labels.json`.
3. Keep both. `head` is the sim's true pose and `helmet_link` is your node's estimate. Both are children of `world`, so there's no TF clash, and RViz can show truth and estimate together.

**Done from Maggie's list (Adhi):** hits now reach the −45° rim; sim head mass = 4.32 kg (helmet stays 1.4 kg, motorcycle); crash report uses `/impact/location` + `/impact/force`; Ctrl-C error silenced; evaluation, sweeps and demo screenshot re-run with 13 sensors.

**Adhi → Maggie (Dec 7): changes to your files, please review.** Asked by Adhi, done by Claude for him; all your tests pass and the results with in-order data are bit-for-bit unchanged (checked on 3 scenarios):
1. **Speed:** `impact_math.cfc_filter` now caches the Butterworth design (`_butter2`). It was redesigned twice per pressure reading, a third of the node's time; the node went from **0.7× to 1.8× real time** at 1 kHz, so it no longer falls behind.
2. **Late IMU data:** `/helmet/severity` for each pressure reading now waits until the IMU has reached that reading's time stamp (at most `imu_wait_s`, 1 s), then uses the same 0.1 s window as before. Under load the IMU sample can be processed after the pressure sample; before, the hit wasn't in the buffer yet and HIC read ~0 live (61 g hit: 0.24 vs 137). New test `test/test_late_imu.py` (IMU 20 ms late: same severity at every stamp; the old code was off by the full 1410 at the hit).
3. **Outputs and TF:** `/helmet/impacts` and `/helmet/severity` now use the same reliable depth-5000 queue as the inputs (depth 10 lost samples when a reader fell behind), and the world→helmet_link TF is broadcast at `tf_rate_hz` (50 Hz) instead of on every 1 kHz IMU reading, which cost a lot of time live and is only used for display.
4. **Live result now:** location 0–1° from the truth, force within 2 %, HIC equal to the detector's (17/17, 10/10, 137/137, 1410/1410).

**Adhi → Mack (Dec 7):** your EKF is wired in as you suggested. `full_system.launch.py` and `demo.launch.py` have `ekf:=true` (the default when `helmet_ekf` is built): starts your launch, turns the `team_stubs` EKF off, and runs the new **`helmet_imu_bridge`**, which builds Maggie's `/helmet/imu` from `/imu/data_raw` + your `/ekf/orientation` (slerp to each IMU stamp) + `/imu/high_g` when the ±16 g accel clips. So Maggie's node now uses your orientation instead of simulator ground truth. Your 20 tests pass; no changes to your files.

**Adhi → Mike (Dec 9): where your node goes.** Make your own package, `helmet_ws/src/helmet_dead_reckoning/` (copy `team_stubs`' `package.xml`, `setup.py`, `setup.cfg` and rename), with the console script **`dead_reckoning_node`**. Nothing else to wire: once it's built, `full_system.launch.py` and `demo.launch.py` start it (`motion:=true` by default) and turn off the dead-reckoning part of `team_stubs`, which is only a ground-truth placeholder for your node. Inputs, timing and the JSON format for `/head_motion/metrics` are in INTERFACES.md ("Dead reckoning contract"); the placeholder in `team_stubs/stubs_node.py` publishes exactly that format, so you can compare against it. Test: `ros2 launch impact_detection demo.launch.py`, then check `~/helmet_logs/crash_*/summary.json` → `context.team["/head_motion/metrics"]`. Push on a branch and open a PR.

**Note for everyone (live runs):** the black-box logger and the dead-reckoning node now finish
their waits on the wall clock too, so a crash log is written even when the simulation ends (and
on Ctrl-C) while a topic is still behind. On a busy laptop (4 cores, browser open) the 1 kHz
topics can fall behind; close other programs for the demo, or use `real_time_factor:=0.5`.

**Also:** if live runs suddenly slow down or lose messages after many Ctrl-C/killed runs, Fast DDS may have stale shared-memory files: `ros2 daemon stop && rm -f /dev/shm/fastrtps_*` (only with no ROS nodes running).

---

## Adhi's part: simulator, impact detection, black box, EMS stub

| Path | What it is |
|---|---|
| `helmet_ws/src/helmet_sim/` | Simulator: ground truth, IMU / high-g / mag / FSR sensor models, 16 scenarios, bag/CSV/MAT export |
| `helmet_ws/src/impact_detection/` | Impact detector, HIC15 / GSI / BrIC, severity, false-impact rejection, black-box logger, EMS alert stub |
| `helmet_ws/src/team_stubs/` | **Placeholder** nodes for whatever teammate node isn't running. With every team package built, none is used |
| `helmet_ws/src/helmet_msgs/` | Shared package: Adhi's messages added (`FsrArray`, `FsrLayout`, `GroundTruth`, `ImpactLabel(Array)`, `ImpactEvent`, `EmsAlert`) alongside Maggie's, which are unchanged |
| `helmet_ws/src/tools/`, `helmet_ws/src/tests/` | Batch evaluation, sweeps, bag_to_csv, MATLAB loader; 106 pytest tests |
| `helmet_ws/docs/INTERFACES.md` | Proposed topics, units and frames |
| `helmet_ws/README_adhi.md` | Full documentation, design notes and results |
| `helmet_ws/results_adhi/` | Evaluation report and parameter sweeps (plots) |

Quick data for everyone: `ros2 run helmet_sim generate --all --seeds 0 1 2 --out data --csv --mat`
