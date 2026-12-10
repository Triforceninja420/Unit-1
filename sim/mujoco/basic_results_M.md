# Basic tier, size M (mid mass, 14.52 kg model)

Pass/fail against the size-scaled human bar (H_r/H_h = 516/1740 = 0.297); the absolute human value and the robot/absolute ratio are information.

| Movement | Metric | Robot | Scaled bar (pass/fail) | Human absolute | Robot / absolute | Result | Unit | Note |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- | :--- | :--- |
| Quiet standing 30 s | CoP mean velocity | 1.84 | 4.54 | 8.33 | 0.221 | PASS | mm/s | realistic sensing, seed 0 |
|  | CoP 95 % ellipse area | 0.0479 | 11 | 125 | 0.000383 | PASS | mm² |  |
| Weight shift | max lateral CoM shift held 3 cycles | 60 |  |  |  | TBD (no baseline) | mm | 122 % of half stance width |
|  | max fore-aft CoM shift held 3 cycles | 35 |  |  |  | TBD (no baseline) | mm |  |
| Slow walk, start/stop | mean speed | 0.0989 | 0.517 | 0.95 | 0.104 | FAIL | m/s | completed with stop |
|  | peak knee angular velocity | 212 | 537 | 293 | 0.724 | FAIL | °/s | human knee toe-off velocity 292.7 °/s (GAIT_GAP_PROPOSAL s2); information |
| Turn in place 90° | duration | 99 | 0.833 | 1.53 | 64.7 | FAIL | s | achieved 5° then fell |
| Forward reach | reach distance | 0.0349 | 0.126 | 0.424 | 0.0824 | FAIL | m | hip flexion 15° |
| Slow arm swing 0.9 Hz | range p2p | 36.3 | 16 | 16 | 2.27 | PASS | ° | standing, not walking |
|  | peak angular velocity | 103 | 105 | 57 | 1.8 | FAIL | °/s |  |

Movements failing the scaled bar: 4 of 6 (weight shift has no baseline: TBD).
Gate (Craig, 22:21): 3 or more Basic failures park the Challenging tier.

Sources: see baselines.py (each value with its citation).
