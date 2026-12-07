# Parameter sweeps

## Sensor noise multiplier
Scenarios: single_low_hit, single_high_hit, oblique_hit, repeated_hits, motorcycle_crash, helmet_drop, helmet_toss, helmet_tap, sensor_glitch, walking, riding, pothole_ride

| noise x nominal | precision | recall | false-impact rejection | severity acc. | HIC15 med/p95 abs err | HIC bias | peak-g err | BrIC err | BrIC bias | FP causes |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1.000 | 1.000 | 1.000 | 0.944 | 4.4 / 10.5 % | -4.1 % | 0.9 % | 0.4 % | -0.2 % | - |
| 3 | 1.000 | 1.000 | 1.000 | 1.000 | 4.0 / 9.0 % | -4.0 % | 0.8 % | 0.4 % | -0.3 % | - |
| 10 | 1.000 | 1.000 | 1.000 | 0.986 | 5.1 / 9.4 % | -5.1 % | 1.4 % | 0.3 % | -0.1 % | - |
| 30 | 0.986 | 1.000 | 0.977 | 0.958 | 4.9 / 15.3 % | -4.1 % | 2.7 % | 0.5 % | +0.1 % | {'tap': 1} |
| 100 | 0.732 | 0.991 | 0.333 | 0.915 | 12.7 / 199.2 % | +5.8 % | 7.7 % | 0.8 % | +0.4 % | {'drop_impact': 15, 'glitch': 11} |

## Absolute trigger floor
Scenarios: single_low_hit, repeated_hits, offroad_ride, pothole_ride, walking

| floor (g) | precision | recall | false-impact rejection | severity acc. | HIC15 med/p95 abs err | HIC bias | peak-g err | BrIC err | BrIC bias | FP causes |
|---|---|---|---|---|---|---|---|---|---|---|
| 4 | 0.608 | 0.987 | 0.114 | 0.979 | 3.9 / 10.4 % | -3.6 % | 0.7 % | 0.4 % | -0.1 % | {'road_bump': 31} |
| 6 | 0.774 | 1.000 | 0.000 | 1.000 | 3.1 / 9.1 % | -3.1 % | 0.8 % | 0.4 % | -0.3 % | {'road_bump': 14} |
| 8 | 1.000 | 1.000 | 1.000 | 0.979 | 4.6 / 10.2 % | -4.6 % | 1.0 % | 0.4 % | -0.2 % | - |
| 10 | 1.000 | 1.000 | nan | 1.000 | 4.8 / 9.6 % | -3.5 % | 1.2 % | 0.3 % | +0.1 % | - |
| 13 | 1.000 | 0.986 | nan | 1.000 | 4.4 / 9.7 % | -4.4 % | 1.1 % | 0.4 % | -0.3 % | - |
| 16 | 1.000 | 0.953 | nan | 1.000 | 4.2 / 8.3 % | -4.0 % | 0.7 % | 0.3 % | -0.1 % | - |
| 20 | 1.000 | 0.859 | nan | 1.000 | 4.1 / 8.5 % | -4.0 % | 1.0 % | 0.4 % | -0.3 % | - |
| 30 | nan | 0.000 | nan | 0.000 | nan / nan % | +nan % | nan % | nan % | +nan % | - |

## Dynamic threshold k (floor lowered to 4 g, off-road vibration)
Scenarios: offroad_ride, riding, pothole_ride, single_low_hit

| k | precision | recall | false-impact rejection | severity acc. | HIC15 med/p95 abs err | HIC bias | peak-g err | BrIC err | BrIC bias | FP causes |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0.436 | 1.000 | 0.114 | 1.000 | 5.0 / 11.4 % | -5.0 % | 0.9 % | 0.3 % | -0.1 % | {'road_bump': 31} |
| 2 | 0.480 | 1.000 | 0.133 | 1.000 | 3.6 / 8.3 % | -3.6 % | 0.7 % | 0.4 % | -0.3 % | {'road_bump': 26} |
| 4 | 0.490 | 1.000 | 0.194 | 1.000 | 4.4 / 7.4 % | -4.4 % | 0.8 % | 0.4 % | -0.1 % | {'road_bump': 25} |
| 6 | 0.500 | 1.000 | 0.172 | 1.000 | 3.6 / 8.2 % | -3.3 % | 1.0 % | 0.4 % | +0.1 % | {'road_bump': 24} |
| 8 | 0.522 | 1.000 | 0.120 | 1.000 | 3.6 / 9.2 % | -3.4 % | 1.1 % | 0.4 % | -0.2 % | {'road_bump': 22} |
| 12 | 0.571 | 1.000 | 0.182 | 1.000 | 4.1 / 6.5 % | -3.9 % | 1.1 % | 0.3 % | -0.0 % | {'road_bump': 18} |

## Minimum pulse duration (taps vs real hits)
Scenarios: helmet_tap, sensor_glitch, single_high_hit, oblique_hit, repeated_hits

| min pulse (ms) | precision | recall | false-impact rejection | severity acc. | HIC15 med/p95 abs err | HIC bias | peak-g err | BrIC err | BrIC bias | FP causes |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.873 | 1.000 | 0.632 | 0.958 | 4.2 / 10.2 % | -3.7 % | 0.7 % | 0.4 % | -0.2 % | {'tap': 7} |
| 2.0 | 0.941 | 1.000 | 0.833 | 1.000 | 3.7 / 9.1 % | -3.7 % | 0.8 % | 0.4 % | -0.3 % | {'tap': 3} |
| 3.0 | 1.000 | 1.000 | 1.000 | 0.979 | 4.8 / 10.1 % | -4.8 % | 1.1 % | 0.3 % | -0.1 % | - |
| 4.0 | 1.000 | 1.000 | 1.000 | 0.979 | 5.0 / 10.0 % | -4.9 % | 1.4 % | 0.2 % | +0.0 % | - |
| 5.0 | 1.000 | 1.000 | 1.000 | 0.958 | 4.8 / 9.8 % | -4.8 % | 0.9 % | 0.2 % | -0.1 % | - |
| 6.0 | 1.000 | 0.984 | 1.000 | 0.979 | 4.5 / 10.8 % | -4.5 % | 0.9 % | 0.4 % | -0.3 % | - |

## IMU sample rate (internal truth fixed at 8 kHz)
Scenarios: single_high_hit, helmet_tap, oblique_hit, helmet_drop

| sample rate (Hz) | precision | recall | false-impact rejection | severity acc. | HIC15 med/p95 abs err | HIC bias | peak-g err | BrIC err | BrIC bias | FP causes |
|---|---|---|---|---|---|---|---|---|---|---|
| 1000 | 1.000 | 1.000 | 1.000 | 0.958 | 5.6 / 9.9 % | -5.6 % | 1.1 % | 0.3 % | -0.1 % | - |
| 2000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.6 / 4.6 % | -0.9 % | 0.7 % | 0.1 % | +0.1 % | - |
| 4000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.4 / 3.0 % | -0.7 % | 0.6 % | 0.2 % | +0.0 % | - |

## High-g accelerometer range
Scenarios: single_high_hit, fall_from_height_worn, motorcycle_crash

| range (g) | precision | recall | false-impact rejection | severity acc. | HIC15 med/p95 abs err | HIC bias | peak-g err | BrIC err | BrIC bias | FP causes |
|---|---|---|---|---|---|---|---|---|---|---|
| 100 | 1.000 | 1.000 | nan | 0.806 | 11.3 / 46.2 % | -11.3 % | 3.6 % | 0.3 % | -0.2 % | - |
| 200 | 1.000 | 1.000 | nan | 1.000 | 4.0 / 9.6 % | -4.0 % | 1.0 % | 0.4 % | -0.3 % | - |
| 400 | 1.000 | 1.000 | nan | 1.000 | 4.7 / 8.1 % | -4.7 % | 1.1 % | 0.3 % | -0.2 % | - |

## Gyro range (BrIC)
Scenarios: oblique_hit, single_high_hit, motorcycle_crash

| range (dps) | precision | recall | false-impact rejection | severity acc. | HIC15 med/p95 abs err | HIC bias | peak-g err | BrIC err | BrIC bias | FP causes |
|---|---|---|---|---|---|---|---|---|---|---|
| 1000 | 1.000 | 1.000 | nan | 0.833 | 6.2 / 10.8 % | -5.6 % | 1.2 % | 20.9 % | -20.9 % | - |
| 2000 | 1.000 | 1.000 | nan | 0.944 | 4.1 / 9.6 % | -4.1 % | 0.9 % | 0.5 % | -0.5 % | - |
| 4000 | 1.000 | 1.000 | nan | 1.000 | 4.9 / 9.0 % | -4.9 % | 1.1 % | 0.2 % | -0.1 % | - |

## IMU 10 cm above head CG: compensation off vs on
Scenarios: oblique_hit, single_high_hit, motorcycle_crash, head_shake

| compensated (0 = no, 1 = yes) | precision | recall | false-impact rejection | severity acc. | HIC15 med/p95 abs err | HIC bias | peak-g err | BrIC err | BrIC bias | FP causes |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1.000 | 1.000 | nan | 0.694 | 46.8 / 255.9 % | +40.9 % | 15.9 % | 0.4 % | -0.2 % | - |
| 1 | 1.000 | 1.000 | nan | 1.000 | 4.9 / 14.6 % | -3.9 % | 1.0 % | 0.4 % | -0.3 % | - |

## FSR array working vs failed (wear check unavailable)
Scenarios: helmet_drop, helmet_toss, fall_from_height_worn, motorcycle_crash, single_high_hit

| FSR (0 = failed, 1 = ok) | precision | recall | false-impact rejection | severity acc. | HIC15 med/p95 abs err | HIC bias | peak-g err | BrIC err | BrIC bias | FP causes |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0.692 | 1.000 | 0.333 | 0.944 | 4.4 / 10.0 % | -4.4 % | 1.0 % | 0.3 % | -0.2 % | {'drop_impact': 16} |
| 1 | 1.000 | 1.000 | 1.000 | 1.000 | 4.0 / 9.6 % | -4.0 % | 1.0 % | 0.4 % | -0.3 % | - |

![sweeps](sweeps.png)