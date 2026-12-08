# Black Box Crash Detection Helmet: simulation, detection, black box (Adhi)

ROS 2 Jazzy workspace covering Adhi's part of the team project:
**Level 1** simulator + sensor models + scenarios + export, **Level 2** detection, HIC15/GSI/BrIC,
severity, black-box crash log, **Level 3** false-impact rejection + EMS alert stub. It also
includes batch evaluation, parameter sweeps, and placeholder teammate nodes so the whole chain
runs end to end today.

```
helmet_ws/src/
  helmet_msgs/        FsrArray, FsrLayout, GroundTruth, ImpactLabel(Array), ImpactEvent, EmsAlert
  helmet_sim/         engine.py (truth), sensor_models.py, scenario.py, simulator.py   <- pure Python
                      sim_node.py, export.py (generate), bag_export.py (bag_to_csv)     <- ROS
                      scenarios/*.yaml (16)
  impact_detection/   metrics.py, severity.py, detector.py, ems.py, blackbox.py,
                      offline.py, evaluation.py                                         <- pure Python
                      detector_node.py, logger_node.py, ems_node.py                     <- thin ROS wrappers
                      imu_bridge_node.py (Maggie's /helmet/imu from Mack's EKF), viz_node.py (demo)
  team_stubs/         PLACEHOLDER for teammate nodes not running (now only Mike's dead reckoning)
  tools/              run_batch.py, evaluate.py, sweep.py, bag_to_csv.py, load_helmet_run.m
  tests/              106 pytest tests (metrics first: fast HIC == brute-force HIC)
docs/INTERFACES.md    topic/units/frames contract to confirm with the team on Nov 19
```

## Quick start

```bash
cd helmet_ws
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
source install/setup.bash
```

**Give teammates data now (Level 1).** This writes deterministic bags + CSV + .mat with no
real-time playback:

```bash
ros2 run helmet_sim generate --all --seeds 0 1 2 --out data --csv --mat
```

Each run folder contains `bag/` (mcap; replay with `ros2 bag play data/<run>/bag --clock`),
`csv/<topic>.csv`, `<run>.mat`, `labels.json` (true impacts) and `scenario.json` (every random
draw, so the run is reproducible). In MATLAB: `run = load_helmet_run('data/motorcycle_crash_s0')`.

**Live system: sim + detector + black box + EMS stub + Mack's EKF + Maggie's estimator**
(each teammate package is used if it is built; `ekf:=false` / `maggie:=false` switch back to
the placeholder; Mike's dead reckoning is still the placeholder):

```bash
ros2 launch impact_detection full_system.launch.py scenario:=motorcycle_crash seed:=0 output_dir:=$HOME/helmet_logs
ros2 service call /alert/cancel std_srvs/srv/Trigger     # the rider's "I'm OK" button, within 15 s
```

Crash logs land in `~/helmet_logs/crash_<id>_<time>_<severity>/`.

**Demo (RViz, half speed):** shows the helmet coloured by status, FSRs glowing with pressure,
my detector's impact arrow (red), Maggie's pressure-array estimate (blue), the head's path,
and the EMS countdown.

```bash
ros2 launch impact_detection demo.launch.py                       # motorcycle crash -> EMS dispatch
ros2 launch impact_detection demo.launch.py scenario:=helmet_drop  # dropped helmet -> rejected (grey)
ros2 service call /alert/cancel std_srvs/srv/Trigger              # cancel during the countdown
```

![demo](results_adhi/demo_rviz.png)

Every crash log's `report.md` now also has a **pressure-array impact estimate** section. For
each hit it lines up Maggie's `/helmet/impacts` and `/helmet/severity` against the detector:
her location, force and peak pressure; angle to the IMU-based and the true contact point; her
HIC and severity class; and whether her severity agrees with mine. Her raw impact rows and
severity stream are saved as `helmet_impacts.csv` and `helmet_severity.csv`.

**Only the detection stack** (against a bag, the teammates' sim, or hardware):

```bash
ros2 launch impact_detection detection.launch.py use_sim_time:=true
ros2 bag play data/motorcycle_crash_s0/bag --clock
```

**Tests and evaluation.** These need no ROS and run from the source tree:

```bash
python3 -m pytest src/tests -q
python3 src/tools/run_batch.py --n 40 --out /tmp/baseline.jsonl         # 16 scenarios x 40 seeds
python3 src/tools/evaluate.py /tmp/baseline.jsonl --out results_adhi/eval_baseline
python3 src/tools/sweep.py --n 12 --out results_adhi/sweeps
```

## Scenarios

| Scenario | What it is | Expected |
|---|---|---|
| idle, walking, riding | normal wear, gait bob, road/engine vibration, head turns | no event |
| pothole_ride, head_shake | 2–7 g body-transmitted bumps; 5–12 rad/s head shaking | no event |
| offroad_ride | 0.3–1 g RMS vibration, many 3–8 g bumps, plus one 12–60 g hit | hit only |
| single_low_hit / single_high_hit | 12–40 g / 80–250 g half-sine, 5–16 ms, random location | detect, low / up to severe |
| oblique_hit | 35–65° glancing hit: modest g, big rotation | detect; BrIC drives severity |
| repeated_hits | 2–4 hits within ~3 s, then a lone hit 7 s later | **2** events (burst merged) |
| motorcycle_crash | ride → brake → pitch-over → airborne (worn free fall) → head–ground impact (severity from speed, height, friction) → tumble with secondary hits → slide → lying still | 1 merged severe/moderate event → EMS |
| fall_from_height_worn | 2.5–3.5 m fall *with the helmet on* | **detect** (free fall must not cause rejection) |
| helmet_drop | unworn, 1–2 m drop, bounce, rest; ~0 g free fall then 200–350 g, 2–5 ms | **reject** (dropped helmet) |
| helmet_toss | unworn helmet tossed onto a bench | **reject** |
| helmet_tap | knuckle tap on the shell, 0.3–1.2 ms | **reject** (too short) |
| sensor_glitch | 1–2 sample EMI spike on the low-g accel only | **reject** (channel disagreement) |

Values in a scenario can be random (`{uniform: [lo, hi]}`, `normal`, `loguniform`, `randint`,
`choice`, and `count:` for repeated hits). Every value is drawn from the seed, so runs are
reproducible. Drop and crash severities are **derived from the physics**: a landing pulse's
amplitude comes from the impact velocity, restitution and friction (A = πΔv / 2T), not picked
by hand.

## Design notes (the choices that aren't obvious)

**Simulator**
* Truth is generated first at 4 kHz (sample rate × oversample). Each sensor sample averages the
  4 truth samples behind it, like an integrating ADC, so a 3 ms pulse is sampled the way a real
  1 kHz part would see it. "HIC from truth" is computed at 4 kHz with no noise.
* Held phases (idle/walk/ride) keep the head on its path with a soft 1 Hz tracking loop
  saturated at 3 g (neck/torso), so position and velocity stay physical after hits.
  Acceleration, velocity and position are integrated together, so they're mutually consistent
  for Mike.
* Phase boundaries blend angular velocity over 80 ms. There are no step changes a body couldn't make.
* Sensor realism: per-axis bias, scale error, quantisation, clipping (±16 g / ±200 g / ±4000 dps),
  gyro random-walk bias (true value published for Mack), mag hard/soft iron, FSR baseline
  pressure when worn (0 when unworn), static ground-contact force while lying still, optional
  IMU lever arm, global `noise_scale`, sensor glitches, dead FSRs.

**Detector** (`detector.py`, the same object in the ROS node and in batch evaluation)
* *Gravity tracker:* the gravity vector is propagated with the gyro and pulled toward the
  accelerometer only while |a| ≈ 1 g. It coasts through impacts and free fall, so the trigger
  signal |a − g| is gravity-free without depending on the EKF (an EKF can diverge exactly
  when it matters).
* *Trigger:* `s ≥ max(floor, mean + k·std)` of s over a 1 s baseline that ends 50 ms before
  the current sample, so the impact itself can't inflate its own threshold.
* *Two-stage output:* a preliminary event about 50 ms after the first pulse (feeds EMS with
  ~0.1 s latency) and a final event after the 2 s post window. Hits inside the window merge;
  events are capped at 10 s.
* *Channel selection:* if the low-g accel clips anywhere in a hit, that hit's metrics use the
  high-g channel.
* *Out-of-order delivery:* separate ROS topics can arrive late (this happened in the live
  test). The detector waits, up to 0.5 s, until high-g and FSR data cover the window before
  computing metrics.
* *Metrics:* HIC15 by cumulative integral, O(n·w), tested equal to brute force and to the
  closed-form optimum. GSI over the pulse. BrIC from per-axis peak ω after an SAE J211 CFC-180
  filter. Angular acceleration by Savitzky–Golay differentiation. Optional rigid-body transfer
  from the IMU to the head CG. HIC-based AIS risk curves.
* *False-impact rejection:* not worn (FSR baseline), pulse too short (taps, below 3 ms) or too
  long (body motion, above 60 ms), low-g/high-g **channel disagreement** (EMI/ESD glitch).
  Free fall alone does **not** reject when the helmet is worn: a person falling off a ladder is
  in free fall too. It only rejects when wear is unknown (FSR failed).
* *Severity:* severe = HIC15 ≥ 700 or BrIC ≥ 1.0. Moderate = HIC15 ≥ 235, BrIC ≥ 0.5,
  ≥ 82 g, or ≥ 5900 rad/s². The thresholds are parameters, and every event lists the reasons
  that fired.

**Black box** (`blackbox.py` + `logger_node.py`)
* The logger subscribes to topics by **runtime type discovery**, so teammates' messages are
  recorded whatever types they pick. The teammate values closest to the impact go into
  `summary.json`, along with the angle between the IMU-based and FSR-based impact locations
  (a cross-check).
* Each crash folder holds `summary.json`, `report.md` (EMS hand-off sheet), one CSV per stream,
  `plot.png` and `manifest.json` (SHA-256 of every file, checked by `verify_crash_log`). Logs
  are written atomically (temp folder + rename) and the oldest are pruned past `max_events`.

**EMS stub:** severe → PENDING immediately, using the preliminary event. Moderate becomes
PENDING if the rider doesn't move for 5 s (possible unconsciousness). A 15 s cancel window
leads to DISPATCHED (logged only). The alert includes posture derived from gravity at rest
("lying on left side").

**Real-time ROS in Python:** at 1 kHz × 3 topics, rclpy's default executor couldn't keep up:
the first live test ran at 0.2× real time and **missed** the primary crash impact. The fixes
were pre-serialised raw publishing in the sim, `EventsExecutor` in every node, 5 s QoS queues,
and decimated live ground truth. The system now holds 1.00× real time on 4 cores, and the sim
logs its effective real-time factor every 5 s so overload is never silent.

## Results

### Baseline: 640 randomized runs (16 scenarios × 40 seeds), nominal sensors
Full report: `results_adhi/eval_baseline/report.md` (confusion matrices, HIC scatter, latency, example crash).

| Metric | Value |
|---|---|
| Precision / recall (real head impacts ≥ 10 g) | **1.000 / 1.000** (320 TP events, 0 FP, 0 FN) |
| False impacts correctly rejected (drops, tosses, taps, glitches that triggered) | **144 / 144** |
| Severity accuracy (low / moderate / severe vs ground truth) | 0.975 (errors sit at class boundaries) |
| HIC15 error vs 4 kHz noise-free truth: median / p95 / bias | 3.8 % / 9.9 % / **−3.7 %** |
| Peak-g error / BrIC error (median) | 0.9 % / 0.3 % |
| Trigger latency after true onset: median / p95 | 1.5 ms / 3.3 ms |
| EMS: PENDING alert after impact (live ROS run) | ~0.2 s (from the preliminary event) |

The baseline is in-distribution, so perfect detection is the expected result, not the
interesting one. The sweeps below show where the system breaks.

### Parameter sweeps (`results_adhi/sweeps/sweeps.md`, `sweeps.png`)

| Sweep | Finding | Recommendation |
|---|---|---|
| Sensor noise ×1…×100 | Clean up to **×10**. At ×30 a few taps pass; at ×100 drops and glitches start getting through (precision 0.73). An early version failed at ×10 because clipped FSR noise looked like "worn". Fixed with a per-sensor median. | Current design has a ~10× noise margin. |
| Trigger floor 4…30 g | Below 8 g, off-road bumps cause false positives (precision 0.61 at 4 g). Above 13 g, low hits are missed (recall 0.86 at 20 g). | Keep **8–10 g**. |
| Dynamic k·σ (floor 4 g, off-road) | Helps only a little (precision 0.44 → 0.57 at k = 12). Discrete bumps aren't part of the vibration σ. | The floor does the real work; k·σ only guards against extreme broadband vibration. |
| Min pulse 1…6 ms | 1–2 ms lets taps through. **3–5 ms is clean.** At 6 ms the first real hits are lost. | 3 ms default (headroom both ways). |
| Sample rate 1/2/4 kHz | Median HIC15 error 5.6 % → 1.6 % → 1.4 %. The −3.7 % bias comes from sampling and averaging shaving peaks, amplified by HIC's a^2.5. | **Sample the high-g channel at ≥ 2 kHz** if the hardware allows (ADXL375-class parts do 3.2 kHz). |
| High-g range 100/200/400 g | 100 g clips severe hits: HIC error 11 %. 200 g and up are fine. | ≥ 200 g. |
| Gyro range 1000/2000/4000 dps | **1000 dps saturates and underestimates BrIC by 21 %.** 2000 dps gives 0.5 %. | ≥ 2000 dps; 4000 dps for margin on oblique hits. |
| IMU lever arm 10 cm | Uncompensated HIC error **47 %**, compensated 4.9 %. | Measure the IMU offset from the head CG and set `imu_lever_arm_m`. |
| FSR array failed | Wear check unavailable. With pure free-fall rejection, recall fell to 0.21 (real crashes and falls rejected). The current rule (free fall + unknown wear → reject only "empty-shell" pulses ≤ 5 ms) keeps **recall at 1.00**, still rejects 8 of 12 hard-floor drops, and accepts soft tosses. | Missing a crash is worse than a cancellable false alarm. Monitor FSR health. |

### Bugs found by testing the real ROS pipeline (all fixed)
1. The first live run hit 0.2× real time and **missed the 182 g crash impact** (queue overflow).
   Fixed with EventsExecutor, pre-serialised publishing, and 5 s queues.
2. High-g data arriving after the IMU sample made the detector call a real hit a "glitch".
   The detector now waits for the auxiliary streams (tested with a 40 ms lag).
3. A one-sample EMI spike was accepted as a low impact. Fixed with the pointwise low-g/high-g
   consistency check.
4. Simulator phase changes stepped angular velocity in one sample, which on a lever arm
   produced fake 100 g events. Every phase boundary is now blended.

## Known limitations / next steps
* Severity thresholds and the HIC/BrIC risk curves are literature values flagged "verify"
  in the code (Takhounts 2013, Zhang 2004, NHTSA). Check them before citing in the report.
* The simulated head is a rigid body with a soft "neck" tracking loop. There is no
  head–neck–torso model, and the resting pose after a crash comes from free tumbling (it can
  end "upright").
* Tosses onto soft surfaces can't be distinguished from head impacts without the FSR wear check.
* Mack's EKF and Maggie's estimator are integrated; Mike's dead reckoning is still the
  ground-truth placeholder in `team_stubs` (`/head_motion/metrics`).
* The EKF has no magnetometer, so its yaw is relative to the starting heading (roll and pitch,
  which Maggie's gravity removal needs, are absolute).
* Python at 1 kHz × 3 topics holds real time on 4 cores with EventsExecutor. Moving the
  detector to C++ would add headroom on embedded hardware.

## Answers to Maggie's questions (team README)

1. **Worn baseline pressure:** about 0.1 kPa per sensor (0.2–1.5 N spread over each sensor's
   ~0.012 m² patch), far below the 20 kPa contact threshold. A 13 g hit already reaches about 27 kPa.
2. **IMU orientation:** yes. `/helmet/imu` carries the orientation, ground truth for now, to be
   replaced by Mack's EKF. `/imu/data_raw` stays a raw IMU (orientation_covariance[0] = −1).
3. **PressureArray:** yes. `/helmet/pressure`, one value per sensor (13 with the −45° rim) in your sensor-ID order, kPa.
4. **Point or patch:** each reading is the force landing on that sensor's share of the shell
   (your Nanson's-formula area) divided by that area. Contact force is spread over the shell
   as a Gaussian in angular distance, σ = 25°, and the spread sums to the true contact force.
5. **Noise:** 3 % multiplicative + 0.05 N additive per sensor (≈ 0.004 kPa), clipped at 0.
   `sensors.noise_scale` scales every noise term.
6. **IMU position:** at the head CG by default (`imu_lever_arm_m: [0,0,0]`). If you set an
   offset, set the same value in your `imu_position_m`.
7. **Truth contact point and force:** yes. In `/sim/labels` and `labels.json`: `location`
   (unit vector), `azimuth_deg`, `elevation_deg`, `contact_force_n` (split into
   `contact_normal_force_n` and `contact_tangential_force_n`), and the onset time.
8. **Repeated hits:** 2–4 hits 0.08–1.0 s apart at random independent locations, then one more
   hit 7–8 s later. Crash runs add 1–3 secondary hits 0.2–0.5 s apart while tumbling.

### Answers to Maggie's second round of questions

1. **HIC about 15 % low on a hard hit at 1 kHz.** It's the sampling. Noise-free half-sine
   pulses sampled exactly like the sim's 1 kHz sensors (each sample = mean of the last 1 ms)
   read low by: 4 ms pulse −22 to −25 %, 6 ms −10 to −14 %, 8 ms −6 %, 10 ms −4 %,
   15 ms −2 %. The peak falls between samples and HIC grows with a^2.5, so short hard hits
   lose the most. At 2 kHz a 6 ms pulse is −3 %; at 4 kHz −1 %. To check in the sim, run
   with `overrides: "{sample_rate_hz: 2000, oversample: 4}"`.
2. **Push vs sideways force.** Done: every label now has `contact_normal_force_n` (into the
   shell, along −location) and `contact_tangential_force_n` (sliding along the shell), with
   normal² + tangential² = `contact_force_n`². Also in `ImpactLabel.msg` and `labels.json`.
3. **`head` vs `helmet_link`.** Keep both names. The sim's `head` frame is the true pose
   (TF world→head from ground truth); your node's `helmet_link` is its own estimate from
   `/helmet/imu` orientation (TF world→helmet_link). Both hang off `world`, so they never
   conflict, and in RViz you can show truth and estimate side by side. If they were one name,
   two nodes would publish the same TF.

Also done from your list: random hits now reach the −45° rim (back of the neck), the sim's
head mass is your 4.32 kg (Yoganandan 2009; the helmet stays 1.4 kg, a motorcycle helmet,
lighter than Funk's football helmets), the crash report uses your per-hit
`/impact/location` and `/impact/force`, `spin()` no longer prints the Ctrl-C
`RuntimeError`, and the evaluation, sweeps and demo screenshot were re-run with 13 sensors.

**For Maggie (live test, Dec 7):** your per-hit `/impact/location` and `/impact/force` match the
truth very well (0–1° and within 3 % on all 4 hits checked). But `/helmet/severity` HIC was
~0 on hits your node located correctly (61 g hit: 0.24 vs 137 detector; 28 g: 7 vs 17), while
the 203 g single hit matched exactly (1410 vs 1410). Likely cause: the pressure callback
computes HIC from the IMU buffer, but `/helmet/pressure` and `/helmet/imu` are separate
topics and under load the IMU samples for that moment can arrive *after* the pressure sample,
so the pulse isn't in the buffer yet. Fix used in Adhi's detector (`detector.py`,
`_aux_ready`): only compute metrics once the IMU buffer's newest stamp has passed the hit's
end, or wait a short time (~0.5 s) for it.


### Team integration (Dec 7)
* **Mack's `helmet_ekf`** runs in `full_system.launch.py` / `demo.launch.py` (`ekf:=true`, the
  default when built); the EKF stub is switched off. `helmet_imu_bridge` builds Maggie's
  `/helmet/imu` from `/imu/data_raw`, Mack's `/ekf/orientation` (slerp to each stamp) and
  `/imu/high_g` on clipped samples, and forwards `/helmet/pressure` right after the matching IMU
  sample. The black box records `/ekf/*` in every crash log.
* **Maggie's node** (changes reviewed in the team README): Butterworth design cached (0.7× →
  1.8× real time) and severity computed only once the IMU has reached each pressure sample's
  stamp. Live with the EKF in the loop: her HIC equals the detector's on every hit
  (17/17, 10/10, 137/137, 1410/1410), location 0–1° from truth, force within 2 %.
* Two bugs found and fixed on the way: the bridge first passed clipped ±16 g samples before
  their high-g reading arrived (HIC read 11 instead of 1410), and stale Fast DDS shared-memory
  files from killed runs made the whole system run at 0.4–0.8× real time
  (`ros2 daemon stop && rm -f /dev/shm/fastrtps_*` with no nodes running).
