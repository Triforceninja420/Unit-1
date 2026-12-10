# MEASUREMENT_CARD.md — Unit-1

Project started 2026-09-15. Design owned by Craig.

**This card is only for Unit-1.**
Do not paste DittoBot ON/OFF/shear/cap-dump numbers here.

Status: **blank until measured.** No companion claim until the tables are filled.

## Phase 0 card

| Field | Value | Unit / notes |
| :--- | :--- | :--- |
| Builder | | Craig unless borrowed bench |
| Date | | YYYY-MM-DD |
| Compute | | Nano 8 GB / NX 16 GB / LAN GPU |
| Model | | name + quant + ctx |
| WAN | | down / up (must have a down row) |
| Greeting latency | | s |
| Normal reply | | s |
| Turns remembered | | n at turn 10 |
| Heater rail V | | V at the pad |
| Skin NTC soak 30 min | | °C |
| Peak skin NTC | | °C (must be ≤41) |
| E-stop drop time | | ms |
| Mute stops STT | | yes/no |
| FSR calibration | | N vs ADC |
| Photo / log | | filename |

```
Compute:
Model + quant:
WAN:
Greeting s / normal reply s:
Skin NTC 30 min / peak:
E-stop drop ms:
Mute stops STT:
```

## Phase 1 card (add later)

| Field | Value |
| :--- | :--- |
| Sleeve wash+dry time | min |
| Sleeve heater peak | °C |
| Clamp / suction peak force | N (35 N cap) |
| Leak-down 30 min | pass/fail |

One row per build. Add rows. Do not overwrite.

## Full-robot bring-up card (gates in `docs/build/BUILDERS_GUIDE.md` section 7)

Blank until measured. One row per reading; copy the card, do not overwrite the repo original. Each pass criterion is in the gate named in the first column.

| Gate | Field | Value | Unit / notes |
| :--- | :--- | :--- | :--- |
| 1 | Kill-switch drop time (5 trials) | | ms; no figure is specified |
| 1 | Contactor opened, bus bar 0 V, 5 of 5 | | pass/fail |
| 2 | 12 V branch 1–4 unloaded output at 12.5 V / 16.8 V in | | V; limit ≤ 12.0 V |
| 2 | 6 V branch 1–5 unloaded output at 12.5 V / 16.8 V in | | V; expected about 6.0 V |
| 2 | SBC branch unloaded output at 12.5 V / 16.8 V in | | V; expected about 12.0 V |
| 2 | OVP trip voltage, each 12 V branch | | V; must be 11.9–12.0 V |
| 2 | Converter temperature after 10 min unloaded | | °C |
| 3 | IMU initialises (I2C 0x68) | | pass/fail |
| 3 | Each controller line checked with scope or analyzer (STS A, STS B, Dynamixel) | | pass/fail, pins used |
| 4 | Servo ID, bus and ping per servo | | 71 rows; IDs from `docs/electrical/pinout.md` |
| 5 | Stall current per servo class (MX-64, XL430, C018, STS3215, STS3032) | | A |
| 5 | Torque limit register value used | | |
| 5 | Knee temperature after the two-leg stand, skin off | | °C after min |
| 6 | Dock contact check, charge current, pack and contact temperature | | |
| 7 | Knee temperature after the stand, skin on | | °C after min |
