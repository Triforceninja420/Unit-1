# Basic tier, size HD (mid mass, 17.38 kg model)

Pass/fail against the size-scaled human bar (H_r/H_h = 584/1740 = 0.336); the absolute human value and the robot/absolute ratio are information.

| Movement | Metric | Robot | Scaled bar (pass/fail) | Human absolute | Robot / absolute | Result | Unit | Note |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- | :--- | :--- |
| Quiet standing 30 s | CoP mean velocity | 2.37 | 4.83 | 8.33 | 0.284 | PASS | mm/s | realistic sensing, seed 0 |
|  | CoP 95 % ellipse area | 0.0684 | 14.1 | 125 | 0.000547 | PASS | mm² |  |
| Weight shift | max lateral CoM shift held 3 cycles | 60 |  |  |  | TBD (no baseline) | mm | 108 % of half stance width |
|  | max fore-aft CoM shift held 3 cycles | 40 |  |  |  | TBD (no baseline) | mm |  |
| Slow walk, start/stop | mean speed | 0.0586 | 0.55 | 0.95 | 0.0617 | FAIL | m/s | completed with stop |
|  | peak knee angular velocity | 200 | 505 | 293 | 0.682 | FAIL | °/s | human knee toe-off velocity 292.7 °/s (GAIT_GAP_PROPOSAL s2); information |
| Turn in place 90° | duration | 5.6 | 0.886 | 1.53 | 3.66 | FAIL | s | 86° |
| Forward reach | reach distance | 0.0452 | 0.142 | 0.424 | 0.107 | FAIL | m | hip flexion 15° |
| Slow arm swing 0.9 Hz | range p2p | 36.5 | 16 | 16 | 2.28 | PASS | ° | standing, not walking |
|  | peak angular velocity | 103 | 98.4 | 57 | 1.81 | PASS | °/s |  |

Movements failing the scaled bar: 3 of 6 (weight shift has no baseline: TBD).
Gate (Craig, 22:21): 3 or more Basic failures park the Challenging tier.

Sources: see baselines.py (each value with its citation).
