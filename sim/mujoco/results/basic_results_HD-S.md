# Basic tier, size HD-S (mid mass, 14.89 kg model)

Pass/fail against the size-scaled human bar (H_r/H_h = 483/1740 = 0.278); the absolute human value and the robot/absolute ratio are information.

| Movement | Metric | Robot | Scaled bar (pass/fail) | Human absolute | Robot / absolute | Result | Unit | Note |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- | :--- | :--- |
| Quiet standing 30 s | CoP mean velocity | 1.47 | 4.39 | 8.33 | 0.177 | PASS | mm/s | realistic sensing, seed 0 |
|  | CoP 95 % ellipse area | 0.0275 | 9.63 | 125 | 0.00022 | PASS | mm² |  |
| Weight shift | max lateral CoM shift held 3 cycles | 60 |  |  |  | TBD (no baseline) | mm | 130 % of half stance width |
|  | max fore-aft CoM shift held 3 cycles | 35 |  |  |  | TBD (no baseline) | mm |  |
| Slow walk, start/stop | mean speed | 0.0946 | 0.501 | 0.95 | 0.0996 | FAIL | m/s | completed with stop |
|  | peak knee angular velocity | 205 | 556 | 293 | 0.7 | FAIL | °/s | human knee toe-off velocity 292.7 °/s (GAIT_GAP_PROPOSAL s2); information |
| Turn in place 90° | duration | 99 | 0.806 | 1.53 | 64.7 | FAIL | s | achieved 9° then fell |
| Forward reach | reach distance | 0.0338 | 0.118 | 0.424 | 0.0798 | FAIL | m | hip flexion 15° |
| Slow arm swing 0.9 Hz | range p2p | 36.2 | 16 | 16 | 2.27 | PASS | ° | standing, not walking |
|  | peak angular velocity | 102 | 108 | 57 | 1.8 | FAIL | °/s |  |

Movements failing the scaled bar: 4 of 6 (weight shift has no baseline: TBD).
Gate (Craig, 22:21): 3 or more Basic failures park the Challenging tier.

Sources: see baselines.py (each value with its citation).
