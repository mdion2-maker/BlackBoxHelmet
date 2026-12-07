# Detection evaluation

Runs: **640** (16 scenarios × 40 random seeds). Sensor overrides: `{}`, detector overrides: `{}`.

| Metric | Value |
|---|---|
| Precision (accepted events that are real head impacts) | **1.000** |
| Recall (real head impacts ≥ 10 g reported) | **1.000** |
| False-impact rejection (triggered non-impacts correctly rejected) | **1.000** |
| Severity accuracy (low/moderate/severe, accepted true impacts) | **0.975** |
| HIC15 error, median abs / p95 abs / median bias | 3.8 % / 9.9 % / -3.7 % |
| Peak-g error, median abs / bias | 0.9 % / -0.7 % |
| BrIC error, median abs / bias | 0.3 % / -0.1 % |
| Trigger latency, median / p95 | 1.50 ms / 3.25 ms |
| Onset-time error, median / p95 abs | +0.58 ms / 0.77 ms |

Event outcomes: `{'TP': 320, 'TN': 144}`  
Rejection reasons: `{'helmet_not_worn': 80, 'pulse_too_short': 28, 'channel_disagreement': 40, 'pulse_too_long': 20}`  
False-positive causes: `none`  
EMS alerts: `{'PENDING': 143, 'DISPATCHED': 5}`

## Per scenario

| Scenario | Runs | Events TP | Events FP | Events correctly rejected | True impacts detected | Missed | Wrongly rejected | False impacts (labels) rejected | EMS pending |
|---|---|---|---|---|---|---|---|---|---|
| fall_from_height_worn | 40 | 40 | 0 | 0 | 40 | 0 | 0 | 0 | 40 |
| head_shake | 40 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| helmet_drop | 40 | 0 | 0 | 40 | 0 | 0 | 0 | 80 | 0 |
| helmet_tap | 40 | 0 | 0 | 24 | 0 | 0 | 0 | 33 | 0 |
| helmet_toss | 40 | 0 | 0 | 40 | 0 | 0 | 0 | 40 | 0 |
| idle | 40 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| motorcycle_crash | 40 | 40 | 0 | 0 | 120 | 0 | 0 | 0 | 40 |
| oblique_hit | 40 | 40 | 0 | 0 | 40 | 0 | 0 | 0 | 13 |
| offroad_ride | 40 | 40 | 0 | 0 | 40 | 0 | 0 | 0 | 0 |
| pothole_ride | 40 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| repeated_hits | 40 | 80 | 0 | 0 | 165 | 0 | 0 | 0 | 24 |
| riding | 40 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| sensor_glitch | 40 | 0 | 0 | 40 | 0 | 0 | 0 | 40 | 0 |
| single_high_hit | 40 | 40 | 0 | 0 | 40 | 0 | 0 | 0 | 26 |
| single_low_hit | 40 | 40 | 0 | 0 | 40 | 0 | 0 | 0 | 0 |
| walking | 40 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Severity confusion (rows true low/moderate/severe; cols predicted low/moderate/severe/missed):

```
  122      0      0    112
    1    117      0      1
    0      7     73     40
```

![confusion](confusion.png)
![hic](hic_error.png)
![latency](latency.png)
![per-scenario](hic_per_scenario.png)
![example](example_crash.png)
