# ASSEMBLY_OUTLINE.md — Unit-1 assembly outline, module by module (backlog item 141)

> **RETIRED 2026-12-12 (Craig, 5:36 AM PT; moved from `docs/build/ASSEMBLY_OUTLINE.md`).** This is the assembly outline of the small-scale build (the six sizes S to HD, 449–584 mm era). It is superseded as the target by the full-size ladder (`docs/overview/FULLSIZE_SIZE_LADDER.md`, six-foot L 1830 mm); no full-size assembly outline exists yet. Content below is unchanged. The small-scale models stay active.

Status: outline by Jade (2026-12-10, about 4:10 AM PT; Craig approved closing this item at 3:45 AM PT). It is a **map**, not a procedure: it names each module, what goes in it, the order, the document that holds the numbers, and the gate that closes it. It repeats no numbers that live elsewhere. Nothing is built; every pass value is a design value until `docs/BENCH_PROCEDURES.md` section 3 is filled in. The step-by-step order of the builder is `docs/build/FAB_GUIDE.md` section 5 and the gates are `docs/build/BUILDERS_GUIDE.md` section 7; this file does not change either.

## Order

| # | Module | What goes in | Document | Closed by |
| :--- | :--- | :--- | :--- | :--- |
| 0 | Servos on the bench | Every servo tested on its rail, IDs set | `docs/electrical/pinout.md`, `docs/build/FAB_GUIDE.md` 5.1 | Gate 4 |
| 1 | Printed frame | Every printed part, post-cured; bare-frame clearance gauge | `docs/parts/print_manifest.json`, `docs/overview/SCALE.md` | Clearance gauge (0.5 mm) |
| 2 | Legs: foot and toes, ankle, shin and knee block, thigh, hip block | Servos with heat spreaders, AK45-10 knee, springs, pins | `docs/mechanical/ANKLE_JOINT.md`, `docs/mechanical/AK45_KNEE_BLOCK.md`, `docs/mechanical/JOINT_STOPS.md` | Range sweep per joint |
| 3 | Pelvis bay | 12 converters on two decks, OVP modules, MEGA fuse, bus bars, TinyBMS; Nexus 6S2P pack on end at L and HD | `docs/mechanical/PELVIS_HOUSING.md` | Gate 0 |
| 4 | Rear pod | Pack (6S1P) at S and M, supercap bank, contactor(s), dock contacts on its rear face | `docs/electrical/CONTACTOR_FIT.md`, `docs/electrical/CHARGING_DOCK.md` | Gates 1 and 2 |
| 5 | Torso | PCM brick, SBC, controller, speakers, fan with its intake panels and window | `docs/mechanical/TORSO_SHELL.md`, `docs/mechanical/TORSO_VENTS.md` | Gate 3 |
| 6 | Spine passage | Harness through the torso floor opening, edge frame fitted first | `docs/mechanical/SPINE_OPENING.md` | Continuity, power off |
| 7 | Harness | Main path, branches, trim, ground, data lines, labels | `docs/build/BUILDERS_GUIDE.md` section 6, `docs/overview/SYSTEMS_SPEC.md` section 11 | Gates 0 to 3 |
| 8 | Arms and hands | Shoulder blocks, elbows (lengthened forearms), sheaths, tendons and take-ups | `docs/mechanical/HANDS.md`, `cad/forearm.scad`, `cad/tendon_takeup.scad` | Gate 5 |
| 9 | Head | Eyes, jaw, neck tilt, LEDs | `docs/mechanical/HEAD_DESIGN.md` | Gate 5 |
| 10 | Bare-frame checks | Kill switch cuts all power with firmware running; range sweep; stand and log the knee temperature | `docs/build/BUILDERS_GUIDE.md` section 7 | Gates 5 and 6 |
| 11 | Skin last | Skin snaps on; windows kept open over the dock contacts and the vents | `docs/thermal/SKIN_OUTSIDE_MODEL.md`, `docs/mechanical/SPINE_OPENING.md` section 5 | Gate 7 |

## Rules that hold for every module

- Do not connect a servo before gates 0 to 3 pass (`docs/build/BUILDERS_GUIDE.md` section 5).
- Pack and contactor go in last in their module and out first; the kill switch operates the contactor coil only.
- No skin before the bare-frame checks are logged.
- Where a document and the CAD disagree, the CAD and the generated pages win and the document is stale; add it to `docs/OPEN_FLAGS.md`.

## Not in this outline

Later-phase articulation (hip flexion to 120°, head ±80°, neck bend, swiveling ankle, knee twist, finger splay, spine bend and rotation, shoulder girdle, the masculine and feminine variants) is **parked** with no design work (Craig, 4:05 AM PT; `docs/DECISIONS.md`). Parts, ordering and stock are the fabricator's.
