# Intermediate tier, size HD-M (mid mass, 16.65 kg model)

Pass/fail against the size-scaled human bar (k = H_r/H_h = 550/1740 = 0.316); sources in baselines.py.

| Movement | Metric | Robot | Scaled bar | Result | Unit | Note |
| :--- | :--- | ---: | ---: | :--- | :--- | :--- |
| Comfortable walk | mean speed | 0.0566 | 0.765 | FAIL | m/s | completed with stop |
| Walking turn 90° | duration |  | 0.821 | TBD | s | achieved 71° then fell |
| Squat | knee flexion held 2 s | 0 | 157 | FAIL | ° | knee limit nan° (design ROM 135° against 154–157° human: Craig's OK pending) |
| Rise from squat (STS proxy) | fastest completed rise |  | 1.12 | TBD | s | human: young adults rise in under 2 s |
| Bend to the floor | hip flexion held | 0 | 120 | FAIL | ° | AAOS hip flexion 120° (angles unchanged) |
|  | hand height above floor |  |  | TBD | m | information; no sourced human value (TBD) |
| Single-leg stance | hold time | 27 | 24.3 | PASS | s | no fall in the window |
| Stairs | step up / down |  |  | NOT RUN |  | needs stair geometry in the MJCF (does not exist) |

Movements failing the scaled bar: 5 of 6.
