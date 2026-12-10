# Basic tier, size HD-M (mid mass, 16.65 kg model)

Pass/fail against the size-scaled human bar (H_r/H_h = 550/1740 = 0.316); the absolute human value and the robot/absolute ratio are information.

| Movement | Metric | Robot | Scaled bar (pass/fail) | Human absolute | Robot / absolute | Result | Unit | Note |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- | :--- | :--- |
| Quiet standing 30 s | CoP mean velocity | 2.06 | 4.69 | 8.33 | 0.247 | PASS | mm/s | realistic sensing, seed 0 |
|  | CoP 95 % ellipse area | 0.0491 | 12.5 | 125 | 0.000393 | PASS | mm² |  |
| Weight shift | max lateral CoM shift held 3 cycles | 60 |  |  |  | TBD (no baseline) | mm | 114 % of half stance width |
|  | max fore-aft CoM shift held 3 cycles | 40 |  |  |  | TBD (no baseline) | mm |  |
| Slow walk, start/stop | mean speed | 0.0566 | 0.534 | 0.95 | 0.0596 | FAIL | m/s | completed with stop |
|  | peak knee angular velocity | 202 | 521 | 293 | 0.691 | FAIL | °/s | human knee toe-off velocity 292.7 °/s (GAIT_GAP_PROPOSAL s2); information |
| Turn in place 90° | duration | 5.6 | 0.86 | 1.53 | 3.66 | FAIL | s | 88° |
| Forward reach | reach distance | 0.0403 | 0.134 | 0.424 | 0.095 | FAIL | m | hip flexion 15° |
| Slow arm swing 0.9 Hz | range p2p | 36.4 | 16 | 16 | 2.28 | PASS | ° | standing, not walking |
|  | peak angular velocity | 103 | 101 | 57 | 1.81 | PASS | °/s |  |

Movements failing the scaled bar: 3 of 6 (weight shift has no baseline: TBD).
Gate (Craig, 22:21): 3 or more Basic failures park the Challenging tier.

Sources: see baselines.py (each value with its citation).
