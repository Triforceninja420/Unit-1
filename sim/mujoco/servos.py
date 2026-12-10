"""Post-switch servo table for the Unit-1 MuJoCo model (milestone 1).

Every number is copied from a manufacturer page / datasheet (URL on each entry) or is derived from
those numbers by the formula stated. Torque is in N.m, speed in rpm, mass in g, size (W, H, D) in mm.
kg.cm -> N.m uses 0.0980665.

The robot's rails (docs/overview/SYSTEMS_SPEC.md section 10): 12 V class set to 11.5 V, and 6 V. For the three
Dynamixel types the e-Manual lists stall torque and no-load speed at 11.1 V and 12.0 V, so the 11.5 V
value is a LINEAR INTERPOLATION between those two published points (derived, not published).
For the Feetech parts the datasheet gives one figure per rail (12 V, or 6 V); they are used as
published (the Feetech 12 V parts are not interpolated: no second point is published -> TBD).
"""

KGCM = 0.0980665
RAIL_12 = 11.5          # V, docs/overview/SYSTEMS_SPEC.md section 10 (12 V branch setpoint)


def _interp(v, v0, y0, v1, y1):
    return y0 + (y1 - y0) * (v - v0) / (v1 - v0)


def _dxl(name, mass, dims, stall_11_1, stall_12, rpm_11_1, rpm_12, url, cont_frac=0.20):
    stall = _interp(RAIL_12, 11.1, stall_11_1, 12.0, stall_12)
    rpm = _interp(RAIL_12, 11.1, rpm_11_1, 12.0, rpm_12)
    return dict(name=name, mass_g=mass, dims_mm=dims, stall_nm=stall, noload_rpm=rpm, rail_v=RAIL_12,
                # continuous: ROBOTIS America "estimated rated torque" = 20 % of stall (docs/overview/SYSTEMS_SPEC.md section 10)
                cont_nm=cont_frac * stall,
                basis=f"{name} e-Manual stall {stall_11_1}/{stall_12} N.m at 11.1/12.0 V, no-load {rpm_11_1}/{rpm_12} rpm; "
                      f"linear interpolation to {RAIL_12} V (derived)",
                url=url)


SERVOS = {
    # ROBOTIS e-Manual pages, fetched 2026-12-09.
    "XM540-W270-T": _dxl("XM540-W270-T", 165.0, (33.5, 58.5, 44.0), 10.0, 10.6, 28, 30,
                         "https://emanual.robotis.com/docs/en/dxl/x/xm540-w270/"),
    # knee servo approved by Craig 2026-12-09 (replaces XM540-W270-T; same X540 case and 165 g)
    "XH540-W150-T": _dxl("XH540-W150-T", 165.0, (33.5, 58.5, 44.0), 6.6, 7.1, 66, 70,
                         "https://emanual.robotis.com/docs/en/dxl/x/xh540-w150/"),
    "XM430-W350-T": _dxl("XM430-W350-T", 82.0, (28.5, 46.5, 34.0), 3.8, 4.1, 43, 46,
                         "https://emanual.robotis.com/docs/en/dxl/x/xm430-w350/"),
    "MX-64AT": _dxl("MX-64AT", 135.0, (40.2, 61.1, 41.0), 5.5, 6.0, 58, 63,
                    "https://emanual.robotis.com/docs/en/dxl/mx/mx-64/"),
    # Feetech product specification PDFs.
    "STS3250": dict(name="STS3250", mass_g=74.5, dims_mm=(45.22, 24.72, 35.0), stall_nm=50 * KGCM, noload_rpm=75.0,
                    rail_v=12.0, cont_nm=16 * KGCM,
                    basis="Feetech spec: 12 V, stall 50 kg.cm, no-load 0.133 s/60 deg = 75 rpm, rated 16 kg.cm, 74.5 g; "
                          "used at the published 12 V figure although the rail is 11.5 V (scaling not published: TBD)",
                    url="https://www.feetech.cn/Data/feetechrc/upload/file/20240120/6384135881578380868917773.pdf"),
    "STS3215": dict(name="STS3215", mass_g=55.0, dims_mm=(45.2, 24.7, 35.0), stall_nm=16.5 * KGCM, noload_rpm=42.0,
                    rail_v=6.0, cont_nm=4.0 * KGCM,
                    basis="Feetech spec PDF at 6 V: stall 16.5 kg.cm, no-load 0.238 s/60 deg = 42 rpm, rated 4 kg.cm, 55 g. "
                          "FLAG: the Feetech web page lists 19.5 kg.cm at 6 V; the spec PDF is used (lower, conservative)",
                    url="https://www.feetechrc.com/Data/feetechrc/upload/file/20260622/6391772523943436695270694.pdf"),
    "STS3032": dict(name="STS3032", mass_g=20.0, dims_mm=(23.2, 12.1, 28.5), stall_nm=4.5 * KGCM, noload_rpm=111.0,
                    rail_v=6.0, cont_nm=1.5 * KGCM,
                    basis="Feetech spec at 6 V: stall 4.5 kg.cm, no-load 0.09 s/60 deg = 111 rpm, rated 1.5 kg.cm, 20 g (repo uses 20 g)",
                    url="https://www.feetech.cn/Data/feetechrc/upload/file/20200611/6372749220559698399729459.pdf"),
}


# Per-toe actuator: one STS3032 per toe through its tendon (TOE1). TOE5 below is the old lumped 5-toe joint (kept for reference).
# Lumped toe actuator (one MTP joint per foot = 5 STS3032 toes in parallel, tendon-driven from the shin).
# docs/overview/SCALE.md tendon check: 5 mm radius spool, toe channel offset 2.7 mm. Joint torque per toe =
# servo torque x 2.7 / 5; joint speed = servo speed x 5 / 2.7. Sheath friction ignored (optimistic).
# ESTIMATE: the switch replaced take-up springs with stepped spools whose radii are not drawn yet; 5 mm is the
# pre-switch figure.
_STS = SERVOS["STS3032"]
_R = 2.7 / 5.0
SERVOS["TOE5"] = dict(name="TOE5 (5 x STS3032 via tendons)", mass_g=0.0, dims_mm=(0, 0, 0),
                      stall_nm=5 * _STS["stall_nm"] * _R, noload_rpm=_STS["noload_rpm"] / _R, rail_v=6.0,
                      cont_nm=5 * _STS["cont_nm"] * _R,
                      basis="5 x STS3032 (4.5 kg.cm stall, 111 rpm at 6 V) through a 5 mm spool and 2.7 mm toe channel offset "
                            "(docs/overview/SCALE.md); friction ignored; spool radius after the switch TBD",
                      url=_STS["url"])
SERVOS["TOE1"] = dict(name="TOE1 (1 x STS3032 via tendon)", mass_g=0.0, dims_mm=(0, 0, 0),
                      stall_nm=_STS["stall_nm"] * _R, noload_rpm=_STS["noload_rpm"] / _R, rail_v=6.0,
                      cont_nm=_STS["cont_nm"] * _R,
                      basis="1 x STS3032 (4.5 kg.cm stall, 111 rpm at 6 V) through a 5 mm spool and 2.7 mm toe channel offset "
                            "(docs/overview/SCALE.md); friction ignored; spool radius after the switch TBD",
                      url=_STS["url"])


# Geared ankle (Craig 2026-12-09 11:21 PM PT: approved for HD-M, L and HD pending the sim; it FAILED his condition, so it is an
# OPTION ONLY and the robot keeps the stock STS3250, docs/mechanical/ANKLE_STAGE.md status; kept as sim data): STS3250 + 2.5:1 spur
# stage, numbers from docs/mechanical/ANKLE_STAGE.md section 2 (stage design job, all ESTIMATES there): ratio 2.5 (50 / 20 teeth),
# efficiency 0.95 -> 11.65 N.m stall, 3.73 N.m rated, 180 deg/s no-load; stage inertia 3.6e-5 kg.m^2 at the joint;
# backlash 0.38-0.61 deg at the joint (nominal 0.5 = gear 0.30 + servo 0.5 / 2.5); 187 g per stage on the shin side.
_A = SERVOS["STS3250"]
ANKLE_RATIO = 2.5
STAGE_EFF = 0.95
# Reflected rotor inertia at the STS3250 output: J_rotor x 345^2 (gear ratio 1/345, Feetech spec PDF section 6-10).
# J_rotor of its coreless motor is not published: 1.0 g.cm^2 = 1e-7 kg.m^2 ESTIMATE (16-22 mm coreless motors list
# roughly 0.5-5 g.cm^2) -> 0.0119 kg.m^2 at the servo output; x ratio^2 at the stage output, plus the stage.
STS3250_ROTOR_KGM2 = 1.0e-7
STS3250_OUT_ARMATURE = STS3250_ROTOR_KGM2 * 345 ** 2
STAGE_ARMATURE = 3.6e-5           # kg.m^2 at the joint, docs/mechanical/ANKLE_STAGE.md section 2
# Backlash: STS3250 gear backlash <= 0.5 deg (Feetech spec PDF section 6-11), inside its own position loop (its encoder
# is on its output). Stage gear backlash 0.30 deg nominal at the joint (0.18-0.41, docs/mechanical/ANKLE_STAGE.md); the servo's
# 0.5 deg is 0.20 deg at the joint. The servo encoder sits before the stage, so it does not see the gear play.
STS3250_BACKLASH_DEG = 0.5
STAGE_BACKLASH_DEG = 0.30
STAGE_MASS_G = 187.0              # per stage, docs/mechanical/ANKLE_STAGE.md section 2 (ESTIMATE); 2 per leg (pitch and roll)
SERVOS["STS3250-G2.5"] = dict(name="STS3250 + 2.5:1 stage", mass_g=_A["mass_g"], dims_mm=_A["dims_mm"],
                              stall_nm=_A["stall_nm"] * ANKLE_RATIO * STAGE_EFF, noload_rpm=_A["noload_rpm"] / ANKLE_RATIO,
                              rail_v=_A["rail_v"], cont_nm=_A["cont_nm"] * ANKLE_RATIO * STAGE_EFF, ratio=ANKLE_RATIO,
                              basis="STS3250 (50 kg.cm stall, 75 rpm, 16 kg.cm rated at 12 V) through the 2.5:1 spur stage of "
                                    "docs/mechanical/ANKLE_STAGE.md, efficiency 0.95 (ESTIMATE): 11.65 N.m stall, 30 rpm = 180 deg/s, "
                                    "3.73 N.m rated (ideal 12.26 / 3.92)",
                              url=_A["url"])

# AK45-10 V3.0 knee (Craig 2026-12-09 11:37 PM PT, all six sizes; CAD on main 00da7c0, sim/ak45_knee.py): CubeMars page /
# bom/ak45_study.py AK45: 7 N.m peak, 2.5 N.m rated, 150 rpm no-load at 24 V (linear in voltage), 262 g, 10:1. Rail 22.2 V
# (6S nominal, 3.7 V/cell, the voltage sim/ak45_knee.py picks the spring at) -> 138.75 rpm no-load. The harness torque-speed
# line is linear from 7 N.m to no-load (ESTIMATE; pessimistic against the vendor droop of about 10 rpm per N.m to 2 N.m).
# Rotor inertia 157.33 g.cm^2 x 10^2 reflected (sim/ak45_knee.py ROTOR_J). Case about 53 x 53 x 43 mm (ESTIMATE box).
AK45_RAIL_V = 22.2
AK45_ARMATURE = 157.33e-7 * 10.0 ** 2
SERVOS["AK45-10"] = dict(name="CubeMars AK45-10 V3.0", mass_g=262.0, dims_mm=(53.0, 53.0, 43.0), stall_nm=7.0,
                         noload_rpm=150.0 * AK45_RAIL_V / 24.0, rail_v=AK45_RAIL_V, cont_nm=2.5, ratio=10.0,
                         basis="CubeMars AK45-10 V3.0 (bom/ak45_study.py): 7 N.m peak, 2.5 N.m rated, 150 rpm at 24 V scaled to 22.2 V",
                         url="https://www.cubemars.com/")
