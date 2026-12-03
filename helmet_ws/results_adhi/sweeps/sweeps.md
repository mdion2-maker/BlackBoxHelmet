# Parameter sweeps

## Sensor noise multiplier
Scenarios: single_low_hit, single_high_hit, oblique_hit, repeated_hits, motorcycle_crash, helmet_drop, helmet_toss, helmet_tap, sensor_glitch, walking, riding, pothole_ride

| noise x nominal | precision | recall | false-impact rejection | severity acc. | HIC15 med/p95 abs err | HIC bias | peak-g err | BrIC err | BrIC bias | FP causes |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1.000 | 1.000 | 1.000 | 0.944 | 4.3 / 10.5 % | -4.3 % | 0.9 % | 0.3 % | -0.2 % | - |
| 3 | 1.000 | 1.000 | 1.000 | 1.000 | 3.7 / 9.0 % | -3.7 % | 0.8 % | 0.4 % | -0.3 % | - |
| 10 | 1.000 | 1.000 | 1.000 | 0.986 | 5.0 / 9.4 % | -5.0 % | 1.6 % | 0.3 % | -0.1 % | - |
| 30 | 0.973 | 1.000 | 0.953 | 0.958 | 4.7 / 14.4 % | -4.1 % | 2.4 % | 0.5 % | +0.1 % | {'tap': 2} |
| 100 | 0.755 | 0.991 | 0.410 | 0.915 | 12.5 / 151.9 % | +5.3 % | 7.1 % | 0.8 % | +0.4 % | {'drop_impact': 12, 'glitch': 11} |

## Absolute trigger floor
Scenarios: single_low_hit, repeated_hits, offroad_ride, pothole_ride, walking

| floor (g) | precision | recall | false-impact rejection | severity acc. | HIC15 med/p95 abs err | HIC bias | peak-g err | BrIC err | BrIC bias | FP causes |
|---|---|---|---|---|---|---|---|---|---|---|
| 4 | 0.608 | 0.987 | 0.114 | 0.979 | 3.8 / 10.7 % | -3.8 % | 0.8 % | 0.3 % | -0.1 % | {'road_bump': 31} |
| 6 | 0.774 | 1.000 | 0.000 | 1.000 | 2.9 / 8.9 % | -2.9 % | 0.7 % | 0.4 % | -0.2 % | {'road_bump': 14} |
| 8 | 1.000 | 1.000 | 1.000 | 0.979 | 4.7 / 10.3 % | -4.7 % | 0.9 % | 0.4 % | -0.2 % | - |
| 10 | 1.000 | 1.000 | nan | 1.000 | 4.5 / 10.0 % | -4.5 % | 1.2 % | 0.3 % | +0.1 % | - |
| 13 | 1.000 | 0.986 | nan | 1.000 | 4.4 / 9.5 % | -4.4 % | 1.0 % | 0.4 % | -0.3 % | - |
| 16 | 1.000 | 0.953 | nan | 1.000 | 4.1 / 9.6 % | -4.1 % | 0.8 % | 0.3 % | -0.1 % | - |
| 20 | 1.000 | 0.803 | nan | 1.000 | 4.1 / 8.1 % | -3.6 % | 1.0 % | 0.3 % | -0.3 % | - |
| 30 | nan | 0.000 | nan | 0.000 | nan / nan % | +nan % | nan % | nan % | +nan % | - |

## Dynamic threshold k (floor lowered to 4 g, off-road vibration)
Scenarios: offroad_ride, riding, pothole_ride, single_low_hit

| k | precision | recall | false-impact rejection | severity acc. | HIC15 med/p95 abs err | HIC bias | peak-g err | BrIC err | BrIC bias | FP causes |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0.436 | 1.000 | 0.114 | 1.000 | 5.2 / 11.7 % | -5.2 % | 1.1 % | 0.3 % | -0.1 % | {'road_bump': 31} |
| 2 | 0.480 | 1.000 | 0.133 | 1.000 | 2.9 / 8.1 % | -2.9 % | 0.5 % | 0.4 % | -0.3 % | {'road_bump': 26} |
| 4 | 0.490 | 1.000 | 0.194 | 1.000 | 4.1 / 5.8 % | -4.1 % | 0.7 % | 0.3 % | -0.2 % | {'road_bump': 25} |
| 6 | 0.500 | 1.000 | 0.172 | 1.000 | 5.2 / 8.9 % | -3.7 % | 1.1 % | 0.4 % | +0.1 % | {'road_bump': 24} |
| 8 | 0.522 | 1.000 | 0.120 | 1.000 | 3.7 / 9.2 % | -3.7 % | 1.0 % | 0.3 % | -0.2 % | {'road_bump': 22} |
| 12 | 0.571 | 1.000 | 0.182 | 1.000 | 4.0 / 6.5 % | -4.0 % | 1.2 % | 0.3 % | -0.0 % | {'road_bump': 18} |

## Minimum pulse duration (taps vs real hits)
Scenarios: helmet_tap, sensor_glitch, single_high_hit, oblique_hit, repeated_hits

| min pulse (ms) | precision | recall | false-impact rejection | severity acc. | HIC15 med/p95 abs err | HIC bias | peak-g err | BrIC err | BrIC bias | FP causes |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 0.873 | 1.000 | 0.632 | 0.958 | 4.1 / 10.1 % | -3.8 % | 0.8 % | 0.4 % | -0.2 % | {'tap': 7} |
| 2.0 | 0.923 | 1.000 | 0.778 | 1.000 | 3.4 / 9.0 % | -3.4 % | 0.7 % | 0.4 % | -0.3 % | {'tap': 4} |
| 3.0 | 1.000 | 1.000 | 1.000 | 0.979 | 4.9 / 10.1 % | -4.9 % | 1.0 % | 0.3 % | -0.2 % | - |
| 4.0 | 1.000 | 1.000 | 1.000 | 0.979 | 4.5 / 10.7 % | -4.5 % | 1.4 % | 0.2 % | +0.0 % | - |
| 5.0 | 1.000 | 1.000 | 1.000 | 0.958 | 4.8 / 9.6 % | -4.8 % | 0.8 % | 0.3 % | -0.1 % | - |
| 6.0 | 1.000 | 0.984 | 1.000 | 0.979 | 4.5 / 10.8 % | -4.5 % | 1.0 % | 0.3 % | -0.3 % | - |

## IMU sample rate (internal truth fixed at 8 kHz)
Scenarios: single_high_hit, helmet_tap, oblique_hit, helmet_drop

| sample rate (Hz) | precision | recall | false-impact rejection | severity acc. | HIC15 med/p95 abs err | HIC bias | peak-g err | BrIC err | BrIC bias | FP causes |
|---|---|---|---|---|---|---|---|---|---|---|
| 1000 | 1.000 | 1.000 | 1.000 | 1.000 | 5.2 / 10.2 % | -5.2 % | 1.0 % | 0.3 % | -0.1 % | - |
| 2000 | 1.000 | 1.000 | 1.000 | 0.958 | 1.8 / 4.9 % | -1.2 % | 0.8 % | 0.2 % | +0.1 % | - |
| 4000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.5 / 3.2 % | -0.6 % | 0.7 % | 0.2 % | +0.0 % | - |

## High-g accelerometer range
Scenarios: single_high_hit, fall_from_height_worn, motorcycle_crash

| range (g) | precision | recall | false-impact rejection | severity acc. | HIC15 med/p95 abs err | HIC bias | peak-g err | BrIC err | BrIC bias | FP causes |
|---|---|---|---|---|---|---|---|---|---|---|
| 100 | 1.000 | 1.000 | nan | 0.778 | 11.3 / 46.8 % | -11.3 % | 3.7 % | 0.3 % | -0.2 % | - |
| 200 | 1.000 | 1.000 | nan | 1.000 | 4.0 / 9.2 % | -4.0 % | 0.9 % | 0.4 % | -0.3 % | - |
| 400 | 1.000 | 1.000 | nan | 1.000 | 4.7 / 8.3 % | -4.7 % | 1.1 % | 0.3 % | -0.2 % | - |

## Gyro range (BrIC)
Scenarios: oblique_hit, single_high_hit, motorcycle_crash

| range (dps) | precision | recall | false-impact rejection | severity acc. | HIC15 med/p95 abs err | HIC bias | peak-g err | BrIC err | BrIC bias | FP causes |
|---|---|---|---|---|---|---|---|---|---|---|
| 1000 | 1.000 | 1.000 | nan | 0.833 | 6.3 / 10.2 % | -5.6 % | 1.2 % | 21.2 % | -21.2 % | - |
| 2000 | 1.000 | 1.000 | nan | 0.972 | 4.0 / 9.2 % | -4.0 % | 0.7 % | 0.5 % | -0.5 % | - |
| 4000 | 1.000 | 1.000 | nan | 1.000 | 4.8 / 9.0 % | -4.8 % | 1.0 % | 0.2 % | -0.1 % | - |

## IMU 10 cm above head CG: compensation off vs on
Scenarios: oblique_hit, single_high_hit, motorcycle_crash, head_shake

| compensated (0 = no, 1 = yes) | precision | recall | false-impact rejection | severity acc. | HIC15 med/p95 abs err | HIC bias | peak-g err | BrIC err | BrIC bias | FP causes |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1.000 | 1.000 | nan | 0.667 | 64.1 / 288.9 % | +61.8 % | 19.2 % | 0.4 % | -0.2 % | - |
| 1 | 1.000 | 1.000 | nan | 1.000 | 4.7 / 15.0 % | -3.2 % | 1.0 % | 0.4 % | -0.3 % | - |

## FSR array working vs failed (wear check unavailable)
Scenarios: helmet_drop, helmet_toss, fall_from_height_worn, motorcycle_crash, single_high_hit

| FSR (0 = failed, 1 = ok) | precision | recall | false-impact rejection | severity acc. | HIC15 med/p95 abs err | HIC bias | peak-g err | BrIC err | BrIC bias | FP causes |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0.692 | 1.000 | 0.333 | 0.944 | 4.4 / 10.0 % | -4.4 % | 1.0 % | 0.3 % | -0.2 % | {'drop_impact': 16} |
| 1 | 1.000 | 1.000 | 1.000 | 1.000 | 4.0 / 9.2 % | -4.0 % | 0.9 % | 0.4 % | -0.3 % | - |

![sweeps](sweeps.png)