# Basic tier, size S (mid mass, 13.34 kg model)

Pass/fail against the size-scaled human bar (H_r/H_h = 449/1740 = 0.258); the absolute human value and the robot/absolute ratio are information.

| Movement | Metric | Robot | Scaled bar (pass/fail) | Human absolute | Robot / absolute | Result | Unit | Note |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- | :--- | :--- |
| Quiet standing 30 s | CoP mean velocity | 1.46 | 4.23 | 8.33 | 0.175 | PASS | mm/s | realistic sensing, seed 0 |
|  | CoP 95 % ellipse area | 0.0295 | 8.32 | 125 | 0.000236 | PASS | mm² |  |
| Weight shift | max lateral CoM shift held 3 cycles | 50 |  |  |  | TBD (no baseline) | mm | 117 % of half stance width |
|  | max fore-aft CoM shift held 3 cycles | 30 |  |  |  | TBD (no baseline) | mm |  |
| Slow walk, start/stop | mean speed | 0.0855 | 0.483 | 0.95 | 0.09 | FAIL | m/s | completed with stop |
|  | peak knee angular velocity | 202 | 576 | 293 | 0.692 | FAIL | °/s | human knee toe-off velocity 292.7 °/s (GAIT_GAP_PROPOSAL s2); information |
| Turn in place 90° | duration | 99 | 0.777 | 1.53 | 64.7 | FAIL | s | achieved 94° then fell |
| Forward reach | reach distance | 0.0421 | 0.109 | 0.424 | 0.0993 | FAIL | m | hip flexion 20° |
| Slow arm swing 0.9 Hz | range p2p | 36.2 | 16 | 16 | 2.26 | PASS | ° | standing, not walking |
|  | peak angular velocity | 102 | 112 | 57 | 1.79 | FAIL | °/s |  |

Movements failing the scaled bar: 4 of 6 (weight shift has no baseline: TBD).
Gate (Craig, 22:21): 3 or more Basic failures park the Challenging tier.

Sources: see baselines.py (each value with its citation).
