# Basic tier, size M (mid mass, 12.60 kg model)

Pass/fail against the size-scaled human bar (H_r/H_h = 516/1740 = 0.297); the absolute human value and the robot/absolute ratio are information.

| Movement | Metric | Robot | Scaled bar (pass/fail) | Human absolute | Robot / absolute | Result | Unit | Note |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- | :--- | :--- |
| Quiet standing 30 s | CoP mean velocity | 446 | 4.54 | 8.33 | 53.6 | FAIL | mm/s | no sensor noise in the sim |
|  | CoP 95 % ellipse area | 9.56e+03 | 11 | 125 | 76.5 | FAIL | mm² |  |
| Weight shift | max lateral CoM shift held 3 cycles | 50 |  |  |  | TBD (no baseline) | mm | 101 % of half stance width |
|  | max fore-aft CoM shift held 3 cycles | 20 |  |  |  | TBD (no baseline) | mm |  |
| Slow walk, start/stop | mean speed | 0.012 | 0.517 | 0.95 | 0.0127 | FAIL | m/s | fell after 2 of 10 steps |
|  | peak knee angular velocity | 167 | 537 | 293 | 0.571 | FAIL | °/s | human knee toe-off velocity 292.7 °/s (GAIT_GAP_PROPOSAL s2); information |
| Turn in place 90° | duration | 99 | 0.833 | 1.53 | 64.7 | FAIL | s | achieved 63° then fell |
| Forward reach | reach distance | 0.0259 | 0.126 | 0.424 | 0.0611 | FAIL | m | hip flexion 25° |
| Slow arm swing 0.9 Hz | range p2p | 36.3 | 16 | 16 | 2.27 | PASS | ° | standing, not walking |
|  | peak angular velocity | 105 | 105 | 57 | 1.85 | PASS | °/s |  |

Movements failing the scaled bar: 4 of 6 (weight shift has no baseline: TBD).
Gate (Craig, 22:21): 3 or more Basic failures park the Challenging tier.

Sources: see baselines.py (each value with its citation).
