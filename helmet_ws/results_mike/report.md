# Dead reckoning evaluation

140 runs (7 scenarios x 20 seeds), 160 accepted impact events. Window: t_onset to t_end + 2 s.

| Scenario | Events | Still at end | Displacement error median / p90 (m) | True displacement median (m) | vs perfect sensors (m) | Net rotation error (deg) | Total rotation error | Impact speed error | vs perfect sensors | True impact speed |
|---|---|---|---|---|---|---|---|---|---|---|
| all | 160 | 130 | 0.212 / 2.338 | 0.002 | 0.208 | 1.00 | 1.4 % | 0.32 m/s (9.9 %) | 0.14 m/s (1.1 %) | 0.01 m/s |
| motorcycle_crash | 20 | 16 | 1.351 / 6.556 | 4.183 | 0.438 | 1.02 | 1.6 % | 0.65 m/s (7.5 %) | 0.31 m/s (3.6 %) | 9.04 m/s |
| fall_from_height_worn | 20 | 20 | 0.053 / 0.061 | 0.010 | 0.011 | 0.58 | 16.3 % | 0.99 m/s (13.0 %) | 0.06 m/s (0.7 %) | 7.34 m/s |
| single_high_hit | 20 | 18 | 0.170 / 0.788 | 0.002 | 0.214 | 0.98 | 0.6 % | 0.26 m/s (nan %) | 0.21 m/s (nan %) | 0.00 m/s |
| single_low_hit | 20 | 19 | 0.083 / 0.185 | 0.002 | 0.065 | 0.22 | 1.2 % | 0.12 m/s (nan %) | 0.07 m/s (nan %) | 0.00 m/s |
| oblique_hit | 20 | 18 | 0.107 / 0.669 | 0.002 | 0.105 | 1.29 | 0.5 % | 0.27 m/s (nan %) | 0.24 m/s (nan %) | 0.00 m/s |
| repeated_hits | 40 | 39 | 0.287 / 2.400 | 0.002 | 0.295 | 1.59 | 1.4 % | 0.28 m/s (nan %) | 0.23 m/s (nan %) | 0.00 m/s |
| offroad_ride | 20 | 0 | 1.227 / 2.755 | 0.123 | 1.222 | 8.77 | 1.7 % | nan m/s (nan %) | nan m/s (nan %) | nan m/s |

![dead reckoning](dead_reckoning.png)
