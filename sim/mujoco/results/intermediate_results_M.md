# Intermediate tier, size M (mid mass, 14.52 kg model)

Pass/fail against the size-scaled human bar (k = H_r/H_h = 516/1740 = 0.297); sources in baselines.py.

| Movement | Metric | Robot | Scaled bar | Result | Unit | Note |
| :--- | :--- | ---: | ---: | :--- | :--- | :--- |
| Comfortable walk | mean speed | 0.0989 | 0.741 | FAIL | m/s | completed with stop |
| Walking turn 90° | duration | 1.6 | 0.795 | FAIL | s | achieved 86° |
| Squat | knee flexion held 2 s | 0 | 157 | FAIL | ° | knee limit nan° (design ROM 135° against 154–157° human: Craig's OK pending) |
| Rise from squat (STS proxy) | fastest completed rise |  | 1.09 | TBD | s | human: young adults rise in under 2 s |
| Bend to the floor | hip flexion held | 0 | 120 | FAIL | ° | AAOS hip flexion 120° (angles unchanged) |
|  | hand height above floor |  |  | TBD | m | information; no sourced human value (TBD) |
| Single-leg stance | hold time | 27 | 23.6 | PASS | s | no fall in the window |
| Stairs | step up / down |  |  | NOT RUN |  | needs stair geometry in the MJCF (does not exist) |

Movements failing the scaled bar: 5 of 6.
