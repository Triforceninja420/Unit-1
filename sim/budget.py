"""Unit-1 mass budget (base size), the single source for the sim. Mirrors docs/overview/SYSTEMS_SPEC.md section 12.

All values in grams, (low, high). Estimates, not measurements; guess lines are labeled in the doc.
"""
import math

RESIN = 1.20          # g/cm3, Formlabs Tough 2000 (docs/overview/SCALE.md)
AL = 2.70             # g/cm3, aluminum, handbook value
STEEL = 7.85          # g/cm3, handbook value

# (name, count, mass g, stall current A, rail V, stall torque kg*cm, continuous torque kg*cm)
# continuous: ROBOTIS America "estimated rated torque" = 20 % of stall (Dynamixel); Feetech rated torque (spec)
SERVOS = [
    ("MX-64AT", 10, 135.0, 4.1, 12, 61.18, 12.24),
    ("XL430-W250-T", 4, 57.2, 1.4, 12, 15.30, 2.86),
    ("ST-3215-C018", 4, 55.0, 2.7, 12, 30.0, 10.0),
    ("STS3215 (elbows)", 2, 55.0, 2.5, 6, None, 4.0),
    ("STS3032 (frame)", 47, 20.0, 1.2, 6, 4.5, 1.5),
    ("STS3032 (eyes, jaw)", 3, 20.0, 1.2, 6, 4.5, 1.5),
    ("STS3215 (neck tilt)", 1, 55.0, 2.5, 6, None, 4.0),
]
FRAME_SERVOS = SERVOS[:5]
FACE_SERVOS = SERVOS[5:]

# printed parts, cm3 from the rendered STLs
PRINTED_CM3 = {"femur x2": 2 * 47.68, "tibia, upper arm, forearm x6 (= old femur)": 6 * 40.53,
               "hip and shoulder blocks x4 (stacked layout)": 4 * 120.57, "toes x2 feet": 2 * 3.75, "fingers x2 hands": 2 * 27.26,
               "palms x2": 2 * 19.13, "forefeet x2": 2 * 10.78}

HARNESS_CU_G = 817.79      # docs/overview/SYSTEMS_SPEC.md section 11
SKIN_G = (443.7, 788.9)    # 3.4 mm average Dragon Skin 10 at 0.45 / 0.60 m
SPREADERS_G = (10 * 40.2 * 61.1 + 4 * 28.5 * 46.5 + 6 * 45.2 * 24.7) * 1.5 / 1000 * AL
SNAP_G = 40 * (0.75 + math.pi / 4 * 1.0 ** 2 * 0.1 * STEEL)


def servo_mass(lst):
    """Total mass in grams of a servo list of (name, count, mass g, ...) tuples."""
    return sum(n * m for _, n, m, *_ in lst)


def lines():
    """Mass lines (name, low g, high g) for the base size; guess lines are labeled in the name."""
    printed = sum(PRINTED_CM3.values()) * RESIN
    fs, face = servo_mass(FRAME_SERVOS), servo_mass(FACE_SERVOS)
    return [
        ("Frame servos", fs, fs), ("Face servos", face, face), ("Printed frame as drawn", printed, printed),
        ("Undrawn structure (guess)", 123, 318), ("Torso servo pack (guess)", 100, 200), ("Bowden sheaths", 103, 103),
        ("Tendon lines, pins, fasteners (guess)", 60, 110), ("ESP32-S3, IMU, signal wiring (guess)", 120, 220),
        ("Harness copper (+ insulation, high)", HARNESS_CU_G, HARNESS_CU_G * 1.34),
        ("Converters, fuses, kill switch, BMS (guess)", 300, 600), ("Aluminum heat spreaders", SPREADERS_G, SPREADERS_G),
        ("SBC module", 28, 28), ("PCM brick (429 g, Craig-approved; sim: >= 376 g for 30 min)", 429, 429), ("Battery cells", 327, 480), ("Skin", SKIN_G[0], SKIN_G[1]),
        ("Skin snap magnets and discs", SNAP_G, SNAP_G), ("Knee assist springs, cords, drums x2 (guess)", 15, 40),
        ("Tendon take-up carriers and springs x40 (guess)", 40, 90), ("Speakers, eye parts, IR, fan, dock contacts (guess)", 50, 150),
    ]


def total_kg():
    """(low, high) total mass of the base size in kg."""
    ls = lines()
    return sum(l[1] for l in ls) / 1000, sum(l[2] for l in ls) / 1000


def stall_current(rail):
    """Sum of servo stall currents (A) on a rail given in volts (6 or 12): a sizing bound, not a duty cycle."""
    return sum(n * a for _, n, _, a, r, *_ in SERVOS if r == rail)


if __name__ == "__main__":
    for l in lines():
        print(f"{l[0]:55s} {l[1]:8.1f} {l[2]:8.1f}")
    print("total kg", total_kg(), "12 V stall A", stall_current(12), "6 V stall A", stall_current(6))
