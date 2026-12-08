## Table 1. Hit detection, location and force (simulated hits)

| Scenario | Hits | Found | Extra outputs | Location error, centroid (deg): median / 90th pct | Location error, fit (deg): median / 90th pct | Peak force error (%): median |
|---|---|---|---|---|---|---|
| single_low_hit | 8 | 8 | 0 | 16.9 / 22.0 | 0.4 / 0.8 | -0.4 |
| single_high_hit | 8 | 8 | 0 | 6.1 / 20.6 | 0.5 / 0.6 | +1.6 |
| oblique_hit | 8 | 8 | 0 | 9.0 / 21.2 | 0.3 / 0.8 | +4.6 |
| repeated_hits | 32 | 32 | 0 | 5.0 / 13.6 | 0.4 / 0.7 | -0.0 |
| motorcycle_crash | 25 | 25 | 0 | 6.7 / 34.8 | 0.4 / 1.0 | +0.6 |
| fall_from_height_worn | 8 | 8 | 0 | 22.8 / 38.8 | 0.3 / 0.5 | -0.0 |
| offroad_ride | 8 | 8 | 0 | 9.0 / 19.9 | 0.6 / 1.1 | -0.6 |
| back_of_neck_hit | 8 | 8 | 0 | 7.9 / 14.7 | 0.8 / 1.4 | +0.3 |
| **all** | 105 | 105 | 0 | 7.4 / 22.2 | 0.4 / 1.0 | +0.1 |
| quiet scenarios (no hits) | 0 | – | 0 | – | – | – |

## Table 2. Location error by where the hit was (fit)

| True elevation | Hits | Centroid (deg): median / 90th pct | Fit (deg): median / 90th pct |
|---|---|---|---|
| above 30 deg | 26 | 7.2 / 12.6 | 0.3 / 0.8 |
| 0 to 30 deg (above ear level) | 25 | 5.0 / 13.6 | 0.4 / 1.1 |
| 0 to -20 deg (just below ear level) | 16 | 3.8 / 8.6 | 0.4 / 0.9 |
| -20 to -45 deg (back of neck / chin level) | 30 | 16.3 / 22.3 | 0.4 / 1.1 |
| below the rim (-45 deg) | 8 | 38.2 / 49.9 | 0.4 / 0.5 |

## Table 3. Location error with other pressure-spread shapes (400 synthetic hits each, anywhere from the rim up)

| Pressure spread shape | Centroid (deg): median / 90th pct | Fit (deg): median / 90th pct |
|---|---|---|
| Gaussian, sigma 15 deg | 15.3 / 25.5 | 0.3 / 2.9 |
| Gaussian, sigma 25 deg (= sim) | 6.5 / 19.0 | 0.4 / 0.8 |
| Gaussian, sigma 40 deg | 7.7 / 18.8 | 0.8 / 1.5 |
| Exponential, 20 deg | 6.7 / 20.6 | 3.7 / 6.2 |
| Cone (linear), 0 at 60 deg | 6.5 / 21.2 | 4.7 / 15.6 |
| Flat cap, 35 deg radius | 13.7 / 26.6 | 13.8 / 27.7 |

## Table 4. Injury measures, node vs simulator truth (hits of 20 g or more)

| Measure | Hits | Median error (%) | Median absolute error (%) | 90th pct absolute error (%) |
|---|---|---|---|---|
| HIC15 | 101 | -4.2 | 4.4 | 8.8 |
| Peak linear g | 101 | -0.9 | 1.0 | 2.7 |
| BrIC | 101 | -0.1 | 0.4 | 0.9 |
| Peak angular acceleration | 101 | +1.8 | 2.1 | 3.7 |
| GSI | 101 | -0.8 | 1.6 | 5.2 |

## Table 5. Latency (live ROS, motorcycle_crash, 1 kHz, 1 CPU core)

| Pressure message in → /helmet/severity out | Median | 95th pct | Max |
|---|---|---|---|
| all readings | 1.25 ms | 6.2 ms | 24 ms |
| readings during hits | 1.14 ms | 2.4 ms | 3.1 ms |
