## Ranked body issues (all three parts)

Ranked by how much human-like motion each one blocks. Type: controller, geometry, actuator, mass or sim gap. Picks for Craig
are at the end; recommendations in [brackets]. Controller fixes go to the walking-controller job (heel lift), which owns
`sim/mujoco/dcm_walk.py` and the `sim/mujoco/walk_*.py` scripts; nothing in the controller was changed here.

1. **Walking is 0.29-0.46 of the slow-walk bar at every size (0.161-0.239 m/s against 0.483-0.550), and 0.24-0.38 of a
   Froude-matched human comfortable walk.** Long steps fall: the back foot stays flat and the stance ankle runs into the
   20 deg dorsiflexion stop (walking job, step dial at S: 7.5 cm holds, 8-13 cm fall). New in this audit: on main as of
   24f047d (the forearm and torso masses now folded into the model), HD-M, L and HD lose foot support at the final stop at
   mid mass (they completed 10 / 10 / 6 steps), and HD falls in the turn, where the committed walking run (before the mass
   fold) held at mid mass. Type: **controller** (heel lift, retune for the current masses), then geometry (dorsiflexion stop).
   The walking job's heel-lift round (DECISIONS, about 5:45 AM PT) found no gain at S: a single-support heel rise needs
   about 5.07 N.m at the ankle against the STS3250's 4.90 N.m stall (estimate), so toe-off is ankle-torque-limited, not
   just a control problem. Fix options: retune on the current models (controller, needed anyway for HD-M / L / HD);
   more ankle pitch torque at the small sizes (the geared stage does not fit at S / HD-S / M); a deeper dorsiflexion stop;
   or a lower Basic speed bar for now. [Retune now; then open ankle torque and dorsiflexion together as one design pick.]
2. **Leg actuators run past their ratings in walking, turning and single-leg stance.** Worst peak / stall 1.27-1.65 in the
   walk (hip pitch MX-64AT at S, ankle pitch STS3250 at HD-S / HD-M, AK45 knee at M / L / HD); worst RMS / continuous
   1.67-3.29 (hip roll XM540 and hip pitch). Single-leg stance holds the 27 s window at every size but the stance hip roll
   runs at 2.72-4.64 x its continuous rating, so it would overheat long before a human's 43 s. Type: **actuator**, partly
   controller (the delivered torque includes the sim's implicit damping outside the clip, and the Dynamixel continuous
   rating is an ESTIMATE of 20 % of stall). Fix options: torque-aware gains and damping in the controller and a measured
   continuous rating (bench) before any hardware change; a bigger hip roll / hip pitch actuator class (major). [Controller and
   bench rating first; bring the hip actuator class back to Craig only if the peaks stay above 1.0 after that.]
3. **Squat depth is 29 deg of knee flexion at every size (human 154 heels down); sit-to-stand and step-up cannot be shown.**
   The 40 deg hold falls with the stance ankle at the 20 deg dorsiflexion stop (foot flat, trunk upright, DCM stand mode).
   A chair-height sit needs about 90 deg. Hip flexion is **not** the limiter here (the hip sat at 8-16 deg). Type:
   **geometry** (dorsiflexion stop) plus **controller** (no heels-up or trunk-lean squat mode). Fix options: a heels-up /
   trunk-lean squat in the controller; a deeper dorsiflexion stop; add a chair and step to the audit model. [Controller
   heels-up squat plus a chair and step in the audit model first; dorsiflexion stays Craig's parked pick.]
4. **Elbow is too weak for its own forearm.** The STS3215 needs 0.99-2.36 x its continuous rating just to hold the forearm
   horizontal (24-57 % of stall), leaves 0.33-0.69 kg of payload at stall and about 0 continuous, and is 0.37-0.64 of the
   human-scaled elbow torque. The shoulder holding the straight arm forward is 0.76-1.96 x its continuous rating (over 1 at
   every size but S). The longer forearms made this worse. Type: **actuator** (and mass: forearm and hand). Fix options:
   a stronger elbow actuator class; move forearm mass (wrist servos) toward the elbow; shorter forearms (geometry). [Stronger
   elbow actuator class; the part pick goes to the fabricator.]
5. **Functional reach with a lean is 0.50-0.69 of the bar.** Even the static bound with no tilt limit (0.104-0.115 m) is
   under the 0.109-0.142 m bar: the support edge is only 55-71 mm ahead of the ankle, so the CoM cannot move far enough
   forward. The arms themselves are long (arm-only reach 1.58-1.69 x a scaled human). Type: **geometry** (foot support),
   not controller. The walking job's hip-lean check (about 5:45 AM PT) agrees: no size reaches its bar (limiters: CoM at the
   foot front edge at S / HD-S / M; ankle stall and the 5.72 N.m hip pitch stall at HD-M / L / HD). That pick is already
   with Craig from the walking job (set the bar to about 0.085-0.095 m, or a longer forefoot and arm), so it is not
   repeated below.
6. **Look radius is 0.54 of a human horizontally (171.5 deg against 320) and 0.58 vertically (129.8 against 225).** The
   stand-in camera's 62.2 deg diagonal lens gives about 51.5 x 39.8 deg (derived, 4:3), the eyes do not carry the camera,
   and head yaw is +-60 (AAOS 60; other tables 80) against a 65 deg hard stop. Type: **geometry / sensor spec**. Fix
   options: a wide-angle camera spec (part pick for the fabricator); head yaw +-80 (needs the 65 deg hard stop and the cable
   loop changed, major); cameras in the eyes. [Spec a wide-angle camera, at least about 120 deg horizontal.]
7. **Hand: no key pinch, opposition unverified, no finger spread; tip pinch 0.42-0.56 of the scaled human; finger speed
   0.46.** Power grip is 4.4-113 N at the firmware cap depending on wrap and sheath friction (scaled human 65-86 N), so it
   is undetermined until bench B23. Craig decided on 2026-12-09 that hand speed and grip-force gaps are known limits, not
   failures. Type: actuator / geometry, parked (articulation item 6). [No change now; bench B23 / B26 settle grip and pinch.]
8. **Bend to the floor fails in the sim (the balance.py proxy falls at 10 deg).** Hip flexion soft limits are 91-103 deg
   against 120, but the static bound holds a 67.5-77.5 deg trunk lean, so the first limiter is the controller (no
   bend mode), then hip flexion. Type: **controller**, then geometry. [Add a bend mode to the controller; hip 120 deg stays
   on the parked list.]
9. **Push recovery is standing-only (no stepping).** Backward is the weakest at 1.5-2.5 N.s (a 0.117-0.150 m/s kick).
   Human value TBD. Type: **controller** (no capture step when standing). [Add a stepping recovery to the controller.]
10. **Missing degrees of freedom** (spine twist / bend, neck side bend, shoulder girdle, knee twist, finger spread, thumb
    abduction): parked later-phase items, listed above. No action.

What passes: quiet standing (0.05-0.12 of the sway bar), the 90 deg turn (0.80-0.93 of the time bar at S-L; HD 1.00 but
fell at the end), arm swing to 36 deg p2p, every upper-body ROM row against AAOS (neck side bend is a missing DOF), hip
extension / abduction / adduction / rotation, knee 135, ankle ROM, single-leg stance hold time, the knee's peak torque for
sit-to-stand and stairs (analytic), arm-only and overhead reach.

### Easy fixes applied (Jade's calls for Craig's review, logged in docs/DECISIONS.md)

- `sim/mujoco/intermediate_tier.py` squat report printed "knee limit nan" when the first drop fell: `knee_limit_deg` is now
  set up front (before: nan, after: 135 deg from the model). Re-ran the squat case at S: unchanged result, limit now prints.
- No soft limit, head yaw or CAD change was made: head yaw +-80 needs the 65 deg hard stop moved (major), and nothing else
  in Parts 1-3 was a soft-limit gap inside existing stops.

### Picks for Craig (major, not applied)

1. Walking speed, now that heel lift gave no gain at S: open the ankle design (more ankle pitch torque at S / HD-S / M
   and dorsiflexion past 20 deg, as one pick), or accept a lower Basic speed bar for now. [Open the ankle design; the
   controller retune on the current masses goes ahead either way.]
2. Hip actuators: hold the actuator class until the controller is torque-aware and the continuous rating is measured on the
   bench. [Hold for now.]
3. Squat / sit-to-stand: try a heels-up, trunk-lean squat in the controller before reopening the 20 deg dorsiflexion stop.
   [Controller first.]
4. Elbow: upgrade the elbow to a stronger actuator class, since it cannot hold its own forearm at its continuous rating at
   five of six sizes. [Upgrade; the part goes to the fabricator.]
5. Reach: already pending from the walking job's hip-lean check (set the bar to about 0.085-0.095 m, or change the foot and
   arm geometry). This audit agrees with that job's recommendation. [Set the bar to what the body reaches now.]
6. Look radius: add a wide-angle camera requirement (at least about 120 deg horizontal) to the camera spec. [Yes.]
7. Head yaw +-80: move the 65 deg hard stop and lengthen the camera / eye cable loop. [Not now; the wide-angle camera gets
   more coverage for less change.]
8. Deeper hip reliefs found by `sim/joint_stops.py --design` at HD-M (10 deg, 10.08 x 1.78 mm, against the stored 7.2 x
   1.27) and L (45 deg, 13.44 x 13.44, against the stored 35 deg, 10.46 x 7.32). They could raise hip flexion at those two
   sizes, but hip flexion is not what limits squat or bend-to-floor in this audit (the dorsiflexion stop and the controller
   are), so the degrees gained were not quantified. [Hold until a bend mode exists and hip flexion becomes the limiter.]

### For the fabricator

- Elbow actuator part pick (if pick 4 is taken), wide-angle camera part pick (if pick 6 is taken), and the measured
  continuous torque of the hip roll and hip pitch servos (bench).
