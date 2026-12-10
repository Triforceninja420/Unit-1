"""docs/electrical/ELECTRONICS.md and hardware/schematics/: generated outputs current, netlist well formed,
fuse rule on every power circuit, pins consistent with the firmware and docs/electrical/pinout.md."""
import os
import re
import runpy
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GEN = os.path.join(ROOT, "hardware", "schematics", "gen_interconnect.py")


def read(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def model():
    return runpy.run_path(GEN, run_name="electronics_model")


def test_generated_outputs_are_current():
    r = subprocess.run([sys.executable, GEN, "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_fuse_rule_on_every_power_circuit():
    g = model()
    for c in g["P"]:
        if c["name"] in ("MAIN-UNFUSED", "MAIN-FUSED"):       # MEGA fuse, not a mini-blade circuit; checked below
            continue
        amp = g["AWG"][c["w6"]][3]
        assert c["f6"] in g["FUSES"], c["name"]
        assert c["bound"] <= c["f6"] <= amp, c["name"]          # bound <= fuse <= wire ampacity
        assert c["f6"] <= 30, c["name"]                         # Keystone 3568 circuit rating
    knee = [c for c in g["P"] if c["name"] == "KNEE"][0]
    assert knee["f6"] == 15 and knee["w6"] == "10"              # the 6S job's proposal checks out


def test_main_feed_flag_uses_the_cited_column():
    g = model()
    assert g["AWG"]["2"][3] == 94 and g["AWG"]["1/0"][3] == 150
    t = read("docs/electrical/ELECTRONICS.md")
    assert "G-1" in t and "94 A" in t
    assert "HOLD" not in t.split("<!-- BEGIN GENERATED")[0] or "no longer on HOLD" in t   # Craig decided G-1, 1:09 AM PT
    main = [c for c in g["P"] if c["name"] == "MAIN-UNFUSED"][0]
    assert main["w6"] == "1/0" and main["f6"] == 125
    assert main["bound"] <= main["f6"] <= g["AWG"]["1/0"][3]      # 91.6 <= 125 <= 150 A
    import csv as _csv, io as _io
    wl = list(_csv.reader(_io.StringIO(read("hardware/schematics/harness_wirelist.csv"))))
    unf = [l for l in wl if l[0] == "MAIN-UNFUSED"][0]
    fus = [l for l in wl if l[0] == "MAIN-FUSED"][0]
    hdr = wl[0]
    col = {n: hdr.index("run_mm_%s" % n) for n in ("S", "HD-S", "M", "HD-M", "L", "HD")}
    assert unf[col["S"]] == "50" and unf[col["M"]] == "50"            # fuse at the pack terminals in the pod (Jade's call)
    assert unf[col["HD-S"]] == "322"                                  # HD-S pack stays in the pelvis
    assert int(fus[col["S"]]) == 250 and int(fus[col["M"]]) == 295    # rest of the about 0.3 m x s main feed


def _netlist():
    t = read("hardware/schematics/unit1_interconnect.net")
    comps = set(re.findall(r'\(comp \(ref "([^"]+)"\)', t))
    nets = re.findall(r'\(net \(code "\d+"\) \(name "([^"]+)"\)((?:\s*\(node \(ref "[^"]+"\) \(pin "[^"]+"\)\))+)', t)
    return comps, [(n, re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)\)', body)) for n, body in nets]


def test_netlist_well_formed():
    comps, nets = _netlist()
    assert len(nets) > 80
    seen = {}
    names = set()
    for name, nodes in nets:
        assert name not in names, name
        names.add(name)
        assert len(nodes) >= 2, name
        for ref, pin in nodes:
            assert ref in comps, (name, ref)
            assert (ref, pin) not in seen, (ref, pin, name, seen.get((ref, pin)))
            seen[(ref, pin)] = name


def test_controller_pins_match_firmware_and_pinout():
    _, nets = _netlist()
    gpio = {}
    for name, nodes in nets:
        for ref, pin in nodes:
            m = re.match(r"GPIO(\d+)", pin)
            if ref == "A1" and m:
                n = int(m.group(1))
                assert n not in gpio, (n, name, gpio.get(n))
                gpio[n] = name.lstrip("/")
    knee = read("firmware/include/knee_ak45_config.h")
    for const, net in [("PIN_CAN_TX", "CAN_TX"), ("PIN_CAN_RX", "CAN_RX"), ("PIN_KILL_SENSE", "KILL_SENSE"), ("PIN_POWER_SENSE", "POWER_SENSE")]:
        n = int(re.search(const + r"\s*=\s*(\d+)", knee).group(1))
        assert gpio.get(n) == net, (const, n)
    cfg = read("firmware/include/config.h")
    for const, net in [("PIN_BUS_TX", "STS_A_TX"), ("PIN_BUS_RX", "STS_A_RX"), ("PIN_BUS_DIR", "STS_A_DIR"),
                       ("PIN_I2C_SDA", "I2C_SDA"), ("PIN_I2C_SCL", "I2C_SCL"), ("PIN_SERVO_ENABLE", "SERVO_ENABLE")]:
        n = int(re.search(const + r"\s*=\s*(\d+)", cfg).group(1))
        assert gpio.get(n) == net, (const, n)
    # never a strapping, UART0, octal-PSRAM or RGB-LED pin (docs/electrical/pinout.md); 19/20 only as the USB link
    for n in (0, 3, 45, 46, 43, 44, 35, 36, 37, 38, 48):
        assert n not in gpio, n
    assert gpio[19] == "USB_DM" and gpio[20] == "USB_DP"
    pin = read("docs/electrical/pinout.md")
    table = pin.split("## MCU pins")[1].split("Pins deliberately")[0]
    rows = [int(m) for m in re.findall(r"^\| [^|]+ \| (\d+) \|", table, re.M)]
    assert len(rows) == len(set(rows)) == 23, rows            # 13 locked + 4 knee + 6 proposed, all distinct
    for fn, n in [("LEG_CUT", 1), ("IR_RX_L", 39), ("EYE_LED_PWM", 40), ("FAN_PWM", 41), ("IR_RX_R", 42), ("FAN_TACH", 47)]:
        assert re.search(r"^\| %s \(proposed\) \| %d \|" % (fn, n), pin, re.M), fn
        assert re.search(r"^\| %s \| %d \|" % (fn, n), read("docs/electrical/ELECTRONICS.md"), re.M), fn


def test_wirelist_covers_every_circuit_and_size():
    g = model()
    rows = read("hardware/schematics/harness_wirelist.csv").splitlines()
    head = rows[0].split(",")
    assert [h for h in head if h.startswith("run_mm_")] == ["run_mm_" + n for n, _, _ in g["SIZES"]]
    ids = {r.split(",")[0] for r in rows[1:]}
    for c in g["P"]:
        for sd in (["L", "R"] if c["n"] == 2 else [""]):
            assert c["name"] + ("-" + sd if sd else "") in ids, c["name"]
    # runs grow with the scale and L and HD share a geometry
    for c in g["P"]:
        L = [g["length"](c, s, H) for _, s, H in g["SIZES"]]
        if c["name"] in ("MAIN-UNFUSED", "MAIN-FUSED"):
            continue    # S and M: fuse at the pack terminals in the pod, so the unfused run drops to 50 mm there
        assert L == sorted(L) and L[-1] == L[-2], c["name"]
