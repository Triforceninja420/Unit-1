"""Conductor bundle cross-sections for the pelvis and torso openings (docs/mechanical/SPINE_OPENING.md, docs/mechanical/PELVIS_HOUSING.md).

The circuits are a SNAPSHOT of hardware/schematics/harness_wirelist.csv (gauge, conductor count) taken 2026-12-10 4:05 AM PT; the electronics job owns the CSV,
so test/mechanical/test_openings.py only warns if a gauge there differs. Bare diameters follow the standard AWG formula d = 0.127 mm x 92^((36 - n) / 39). Insulation
wall, cable ODs of the USB, vendor and CAN cables and the fill rule are ESTIMATES (silicone wire OD is TBD for the fabricator, docs/electrical/ELECTRONICS.md section 4)."""
import math

FILL = 0.40          # share of an opening the bundle may fill (Jade's call: leaves room for strain-relief ties, service loops and the connector bodies are NOT in it)
SPARE = 1.25         # allowance for circuits not yet in the wire list (temperature sensors, kill-switch loop, BMS sense leads): Jade's call


def awg_mm(n):
    return 0.127 * 92.0 ** ((36.0 - n) / 39.0)


def wall_mm(n):
    """Insulation wall per conductor, ESTIMATE: thicker on power gauges."""
    return 0.6 if n <= 12 else (0.4 if n <= 18 else 0.25)


def od_mm(n):
    return awg_mm(n) + 2 * wall_mm(n)


def cond_area(n):
    return math.pi / 4.0 * od_mm(n) ** 2


# id -> (kind, [(gauge, count)] or ("cable", OD mm))      power pair = 2 x gauge; multi-core = count x the larger listed gauge (conservative)
CIRCUITS = {
    "IN-HIP-L": [(10, 2)], "IN-HIP-R": [(10, 2)], "IN-ANK-L": [(12, 2)], "IN-ANK-R": [(12, 2)], "IN-ARM-L": [(10, 2)], "IN-ARM-R": [(10, 2)],
    "IN-HAND-L": [(10, 2)], "IN-HAND-R": [(10, 2)], "IN-TOEARM-L": [(12, 2)], "IN-TOEARM-R": [(12, 2)], "IN-HEAD": [(14, 2)], "IN-SBC": [(14, 2)],
    "IN-LOGIC": [(16, 2)],
    "OUT-ARM-L": [(10, 2)], "OUT-ARM-R": [(10, 2)], "OUT-HAND-L": [(8, 2)], "OUT-HAND-R": [(8, 2)], "SUB-ARM6-L": [(12, 2)], "SUB-ARM6-R": [(12, 2)],
    "OUT-HEAD": [(10, 2)], "OUT-SBC": [(12, 2)], "KNEE-L": [(10, 2)], "KNEE-R": [(10, 2)],
    "DXL-ARM-L": [(24, 2)], "DXL-ARM-R": [(24, 2)], "STSB-HAND-L": [(24, 2)], "STSB-HAND-R": [(24, 2)], "STSB-ARM-L": [(24, 2)], "STSB-ARM-R": [(24, 2)],
    "STSB-HEAD": [(24, 2)], "SENSE-KILL": [(24, 2)], "SENSE-PWR": [(24, 2)], "LEG-CUT": [(24, 2)], "SERVO-EN": [(24, 2)],
    "IMU-I2C": [(26, 4)], "IR-L": [(26, 3)], "IR-R": [(26, 3)], "EYE": [(24, 2)], "FAN": [(26, 3)], "AUDIO-I2S": [(26, 5)], "SPK-L": [(22, 2)], "SPK-R": [(22, 2)],
    "DOCK-SENSE": [(26, 2)], "DXL-LEG-L": [(24, 2)], "DXL-LEG-R": [(24, 2)], "STSA-L": [(24, 2)], "STSA-R": [(24, 2)],
    "USB-LINK": ("cable", 4.5), "BMS-UART": ("cable", 4.5), "CAN-L": ("cable", 6.0), "CAN-R": ("cable", 6.0),   # cable ODs: ESTIMATE
}

# Pelvis -> torso (through the spine opening). A: the controller board sits in the pelvis; B (the design case): it sits in the torso, so every signal circuit crosses.
SPINE_A = ["OUT-ARM-L", "OUT-ARM-R", "OUT-HAND-L", "OUT-HAND-R", "SUB-ARM6-L", "SUB-ARM6-R", "OUT-HEAD", "OUT-SBC",
           "DXL-ARM-L", "DXL-ARM-R", "STSB-HAND-L", "STSB-HAND-R", "STSB-ARM-L", "STSB-ARM-R", "STSB-HEAD", "USB-LINK", "BMS-UART", "IMU-I2C",
           "EYE", "FAN", "AUDIO-I2S", "SPK-L", "SPK-R"]
SPINE_B_EXTRA = ["IR-L", "IR-R", "SENSE-KILL", "SENSE-PWR", "LEG-CUT", "SERVO-EN", "CAN-L", "CAN-R", "DXL-LEG-L", "DXL-LEG-R", "STSA-L", "STSA-R", "DOCK-SENSE"]
# Pod -> pelvis (through the rear window of the bay back wall): converter input pairs, the knee feeds and the pod's sense pairs
REAR = ["IN-HIP-L", "IN-HIP-R", "IN-ANK-L", "IN-ANK-R", "IN-ARM-L", "IN-ARM-R", "IN-HAND-L", "IN-HAND-R", "IN-TOEARM-L", "IN-TOEARM-R", "IN-HEAD", "IN-SBC",
        "IN-LOGIC", "KNEE-L", "KNEE-R", "SENSE-KILL", "SENSE-PWR"]


def circuit_area(cid):
    spec = CIRCUITS[cid]
    if isinstance(spec, tuple):
        return math.pi / 4.0 * spec[1] ** 2, 1
    return sum(c * cond_area(g) for g, c in spec), sum(c for _, c in spec)


def bundle(ids):
    a = n = 0
    for i in ids:
        x, k = circuit_area(i)
        a += x
        n += k
    return a, n


def opening_area(ids):
    """Opening area (mm2) that holds the bundle (+ the spare allowance) at FILL."""
    a, _ = bundle(ids)
    return a * SPARE / FILL
