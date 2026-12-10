#!/usr/bin/env python3
"""Reserve-bank electronics schematic (Unit-1, 6S bus, 10S supercap string), functional level.
Every symbol is a generic stand-in; the required characteristics are in docs/electrical/RESERVE_BANK_ELECTRONICS.md.
Wires are attached to exact pin connection points (Sch.pin); buses are split into segments that end at each
tap, because KiCad 9 joins wires only at segment ends. Cross-block links use global labels of the same name."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ksym import Sch

class B:
    def __init__(s, sch): s.s = sch
    def P(s, lib, name, ref, val, x, y, angle=0, ref_at=None, val_at=None):
        s.s.sym(lib, name, ref, val, x, y, angle=angle, ref_at=ref_at, val_at=val_at)
        return lambda n: s.s.pin(ref, n)
    def L(s, a, b):
        if abs(a[0] - b[0]) > 1e-6 or abs(a[1] - b[1]) > 1e-6:
            s.s.wire(a[0], a[1], b[0], b[1])
    def gnd(s, ref, p, drop=2.54):
        s.s.n += 1
        s.s.sym("power", "GND", ref, "GND", p[0], p[1] + drop)
        s.L(p, (p[0], p[1] + drop))

def power_path(s, b):
    T = s.text
    T("POWER PATH. 6S bus 18.0-25.2 V. Reserve bank C1 = one 10S string of 350 F supercapacitors (35 F, 27 V) in the rear pod (Craig 2026-12-10 12:37 AM PT: the pod grows to fit it).", 15.24, 15.24, 2.0)
    T("Ideal-diode OR-ing: Q1 passes +B to +L and blocks bank back-feed into +B; Q2 passes bank power to +L. The bank charges only through the current-limited charge path U4 + D_CHG.", 15.24, 20.32, 1.5)
    T("F_BANK is the bank feed fuse DOWNSTREAM of the isolating diode Q2: a short on the load side cannot be fed unprotected by the bank (Jade's call for Craig's review). Rating 30 A on 6 AWG, above the 18.5 A worst lifted-window bus current incl. fuse derating; replaces the 15 A.", 15.24, 24.13, 1.5)
    yb, ybk = 50.8, 96.52
    xa, xc, kor = 40.64, 30.48, 101.6

    s.label("MAIN_BUS_+B", 20.32, yb, 180)
    d1 = b.P("Device", "D", "Q1", "ideal diode, +B to +L", 45.72, yb, angle=180, ref_at=(43.18, 45.72), val_at=(35.56, 54.61))
    s.bus(yb, 20.32, [xc, xa, d1(2)[0]])

    # K2 non-leg contactor, above +B
    k2 = b.P("Switch", "SW_SPST", "K2", "EV100 non-leg contactor", xa, 35.56, angle=90, ref_at=(43.18, 38.1), val_at=(43.18, 40.64))
    b.L((xa, yb), k2(1))
    b.L(k2(2), (xa, 30.48))
    s.wire(xa, 30.48, 60.96, 30.48)
    s.label("NONLEG_BUS", 60.96, 30.48, 0)

    # +L and K3
    k3 = b.P("Switch", "SW_SPST", "K3", "EV100 leg contactor", 127.0, yb, angle=0, ref_at=(124.46, 45.72), val_at=(119.38, 55.88))
    s.bus(yb, d1(1)[0], [kor, k3(1)[0]])
    b.L(k3(2), (152.4, yb))
    s.label("LEG_IN_FUSE_BUS", 152.4, yb, 0)
    s.label("+L", 86.36, yb, 0)

    # bank line
    s.label("BANK+", 15.24, ybk, 180)
    c1 = b.P("Device", "C_Polarized", "C1", "reserve bank 10S x 350 F", 25.4, ybk + 3.81, ref_at=(15.24, 100.33), val_at=(15.24, 102.87))
    b.gnd("#GND1", c1(2))
    q2 = b.P("Device", "D", "Q2", "ideal diode, bank to +L", 60.96, ybk, angle=180, ref_at=(58.42, 91.44), val_at=(52.07, 100.33))
    fb = b.P("Device", "Fuse", "F_BANK", "30 A bank feed fuse", 83.82, ybk, angle=90, ref_at=(81.28, 91.44), val_at=(76.2, 100.33))
    b.L(q2(1), fb(1))
    b.L(fb(2), (kor, ybk))
    b.L((kor, ybk), (kor, yb))

    # charge path
    u4 = b.P("Device", "R", "U4", "charge limiter 2 A (stand-in)", xc, 69.85, ref_at=(33.02, 67.31), val_at=(33.02, 71.12))
    dc = b.P("Device", "D", "D_CHG", "blocking diode", xc, 83.82, angle=90, ref_at=(33.02, 82.55), val_at=(33.02, 85.09))
    s.wire(xc, yb, xc, u4(1)[1])
    b.L(u4(2), dc(2))
    b.L(dc(1), (xc, ybk))
    s.bus(ybk, 15.24, [c1(1)[0], xc, q2(2)[0]])




def control(s, b):
    T = s.text
    T("SENSE, 15 s WATCHDOG AND K3 COIL CONTROL (safety board). Logic supply VLOG (12 V) from BANK+ via F_LOG: it keeps working while +B is lost.", 15.24, 132.08, 2.0)
    T("U5 compares +B (R1/R2 divider) with VREF (trip 18.3 V at +B). WDG_START goes active when +B < 18.3 V and triggers the 15 s timer U6.", 15.24, 137.16, 1.5)

    # ---- +B divider ----
    xin = 35.56
    ytop = 147.32
    s.label("MAIN_BUS_+B", 20.32, ytop, 180)
    s.wire(20.32, ytop, xin, ytop)
    rt = b.P("Device", "R", "R1", "top", xin, ytop + 7.62, ref_at=(38.1, ytop + 6.35), val_at=(38.1, ytop + 8.89))
    rb = b.P("Device", "R", "R2", "bottom", xin, ytop + 22.86, ref_at=(38.1, ytop + 21.59), val_at=(38.1, ytop + 24.13))
    s.wire(xin, ytop, xin, rt(1)[1])
    b.L(rt(2), rb(1))
    b.gnd("#GND5", rb(2))
    ym = (rt(2)[1] + rb(1)[1]) / 2

    # ---- comparator U5 ----
    u5 = b.P("Comparator", "LM393", "U5", "comparator, +B < 18.3 V", 66.04, ytop + 15.24, ref_at=(60.96, ytop + 2.54), val_at=(53.34, ytop + 27.94))
    # divider -> U5 '+' (pin 3, upper left); VREF -> U5 '-' (pin 2, lower left):
    # open-collector output is LOW when +B is below 18.3 V, which is the low-going trigger the 555 needs
    p_plus = u5(3)
    p_minus = u5(2)
    s.vbus(xin, rt(2)[1], [ym], rb(1)[1])
    xr = xin + 7.62
    s.wire(xin, ym, xr, ym)
    s.wire(xr, ym, xr, p_plus[1])
    s.wire(xr, p_plus[1], p_plus[0], p_plus[1])
    s.label("VREF", p_minus[0] - 10.16, p_minus[1], 180)
    s.wire(p_minus[0] - 10.16, p_minus[1], p_minus[0], p_minus[1])
    out = u5(1)
    s.wire(out[0], out[1], out[0] + 10.16, out[1])
    s.label("WDG_START", out[0] + 10.16, out[1], 0)

    # ---- 555 monostable U6 ----
    x6 = 139.7
    y6 = ytop + 15.24
    u6 = b.P("Timer", "NE555P", "U6", "15 s watchdog (stand-in)", x6, y6, ref_at=(x6 - 7.62, y6 - 15.24), val_at=(x6 - 10.16, y6 + 15.24))
    s.label("WDG_START", u6(2)[0] - 10.16, u6(2)[1], 180)
    s.wire(u6(2)[0] - 10.16, u6(2)[1], u6(2)[0], u6(2)[1])
    xt = u6(7)[0] + 10.16
    dis, thr = u6(7), u6(6)
    s.wire(dis[0], dis[1], xt, dis[1])
    s.wire(thr[0], thr[1], xt, thr[1])
    s.vbus(xt, dis[1], [thr[1]])
    r3 = b.P("Device", "R", "R3", "1.36 M", xt, dis[1] - 7.62, ref_at=(xt - 12.7, dis[1] - 8.89), val_at=(xt - 12.7, dis[1] - 6.35))
    b.L((xt, dis[1]), r3(2))
    s.label("VLOG", xt, r3(1)[1] - 5.08, 90)
    s.wire(xt, r3(1)[1] - 5.08, xt, r3(1)[1])
    ct = b.P("Device", "C_Polarized", "C_T", "10 uF", xt, thr[1] + 7.62, ref_at=(xt + 2.54, thr[1] + 6.35), val_at=(xt + 2.54, thr[1] + 8.89))
    b.L((xt, thr[1]), ct(1))
    b.gnd("#GND6", ct(2))
    q = u6(3)
    s.wire(q[0], q[1], q[0] + 3.81, q[1])
    s.label("WDG_15S", q[0] + 3.81, q[1], 0)
    vc = u6(8)
    s.label("VLOG", vc[0], vc[1] - 3.81, 90)
    s.wire(vc[0], vc[1] - 3.81, vc[0], vc[1])
    gp_ = u6(1)
    b.gnd("#GND12", gp_)
    s.nc(*u6(5))
    rp = u6(4)
    s.wire(rp[0], rp[1], rp[0] - 5.08, rp[1])
    s.label("VLOG", rp[0] - 5.08, rp[1], 180)


    # ---- cut latch + K3 coil loop ----
    xl = 236.22
    yl = ytop + 15.24
    s.rect(xl - 12.7, yl - 12.7, xl + 12.7, yl + 12.7)
    T("U7 CUT LATCH (set-reset)", xl - 11.43, yl - 8.89, 1.27)
    T("SET: WDG_15S or LEG_CUT", xl - 11.43, yl - 3.81, 1.0)
    T("RESET: only when +B is back", xl - 11.43, yl + 8.89, 1.0)
    T("output low = K3 coil on", xl - 11.43, yl + 3.81, 1.0)
    for nm, dy in (("WDG_15S", -5.08), ("LEG_CUT", 5.08)):
        s.label(nm, xl - 25.4, yl + dy, 180)
        s.wire(xl - 25.4, yl + dy, xl - 12.7, yl + dy)
    # reset sense from +B: enters from the left above the SET inputs
    s.label("MAIN_BUS_+B", xl - 25.4, yl - 10.16, 180)
    s.wire(xl - 25.4, yl - 10.16, xl - 12.7, yl - 10.16)
    # latch output (active low) to Q3 gate
    drv = b.P("Device", "Q_NMOS", "Q3", "K3 coil driver", xl + 30.48, yl + 5.08, ref_at=(xl + 33.02, yl + 12.7), val_at=(xl + 33.02, yl + 15.24))
    gp = drv("G")
    s.wire(xl + 12.7, yl, xl + 20.32, yl)
    s.wire(xl + 20.32, yl, xl + 20.32, gp[1])
    s.wire(xl + 20.32, gp[1], gp[0], gp[1])
    # K3 coil loop: +L -> F_K3 -> S1B (service disconnect pole B) -> K3 coil -> Q3 drain; Q3 source -> GND
    xd = drv("D")[0]
    coil = b.P("Device", "L", "K3_COIL", "K3 coil", xd, drv("D")[1] - 7.62, ref_at=(xd + 2.54, drv("D")[1] - 8.89), val_at=(xd + 2.54, drv("D")[1] - 6.35))
    ctop = min([coil(1), coil(2)], key=lambda p: p[1]); cbot = max([coil(1), coil(2)], key=lambda p: p[1])
    b.L(cbot, drv("D"))
    b.gnd("#GND7", drv("S"))
    # above coil: service disconnect pole B and fuse
    sb = b.P("Switch", "SW_SPST", "S1B", "service disc. pole B", xd, ctop[1] - 10.16, angle=90, ref_at=(xd + 2.54, ctop[1] - 11.43), val_at=(xd + 2.54, ctop[1] - 8.89))
    sb_bot = max([sb(1), sb(2)], key=lambda p: p[1]); sb_top = min([sb(1), sb(2)], key=lambda p: p[1])
    b.L(sb_bot, ctop)
    fk = b.P("Device", "Fuse", "F_K3", "3 A", xd, sb_top[1] - 7.62, ref_at=(xd + 2.54, sb_top[1] - 8.89), val_at=(xd + 2.54, sb_top[1] - 6.35))
    fk_bot = max([fk(1), fk(2)], key=lambda p: p[1]); fk_top = min([fk(1), fk(2)], key=lambda p: p[1])
    b.L(fk_bot, sb_top)
    s.label("+L", xd, fk_top[1] - 5.08, 90)
    s.wire(xd, fk_top[1] - 5.08, xd, fk_top[1])
    T("U6 monostable, t = 1.1 x R3 x C_T = 1.1 x 1.36 MOhm x 10 uF = 15.0 s (1 % parts for 15 +/- 1 s of B30; set on the bench).", 101.6, ytop + 45.72, 1.27)



def discharge(s, b):
    T = s.text
    y0 = 259.08
    T("BANK DISCHARGE, SERVICE DISCONNECT AND BANK-SAFE INDICATOR. Bank C1 stores 11.1 kJ at 25.2 V. R_BLEED (switched bleeder, about 10.6 Ohm) and R_DIS (service discharge, about 1.06 Ohm) are OFF-BOARD power resistors.", 15.24, y0, 2.0)
    T("All three poles of the manual service disconnect S1 are mechanically linked and latch open (one-way until reset): A opens the K1 (GV200) coil loop, B opens the K3 coil loop, C closes R_DIS across the bank.", 15.24, y0 + 5.08, 1.5)
    yb = y0 + 25.4          # BANK+ line
    s.label("BANK+", 20.32, yb, 180)

    # ---- switched bleeder: BANK+ -> F_BL -> K_BL (NC, closed when coil unpowered) -> R_BLEED -> GND
    x1 = 45.72
    s.vbus(yb, yb, [])
    fbl = b.P("Device", "Fuse", "F_BL", "5 A", x1, yb + 7.62, ref_at=(x1 + 2.54, yb + 6.35), val_at=(x1 + 2.54, yb + 8.89))
    ft = min([fbl(1), fbl(2)], key=lambda p: p[1]); fb_ = max([fbl(1), fbl(2)], key=lambda p: p[1])
    s.wire(x1, yb, x1, ft[1])
    kbl = b.P("Switch", "SW_SPST", "K_BL", "bleeder relay, NC (closed unpowered)", x1, fb_[1] + 10.16, angle=90, ref_at=(x1 + 2.54, fb_[1] + 8.89), val_at=(x1 + 2.54, fb_[1] + 11.43))
    kt = min([kbl(1), kbl(2)], key=lambda p: p[1]); kb = max([kbl(1), kbl(2)], key=lambda p: p[1])
    b.L(fb_, kt)
    rbl = b.P("Device", "R", "R_BLEED", "about 10.6 Ohm, 60 W peak", x1, kb[1] + 7.62, ref_at=(x1 + 2.54, kb[1] + 6.35), val_at=(x1 + 2.54, kb[1] + 8.89))
    rt = min([rbl(1), rbl(2)], key=lambda p: p[1]); rb_ = max([rbl(1), rbl(2)], key=lambda p: p[1])
    b.L(kb, rt)
    b.gnd("#GND8", rb_)

    # ---- service discharge: BANK+ -> F_DIS -> S1C (NO, closes when operated) -> R_DIS -> GND
    x2 = 101.6
    fds = b.P("Device", "Fuse", "F_DIS", "30 A", x2, yb + 7.62, ref_at=(x2 + 2.54, yb + 6.35), val_at=(x2 + 2.54, yb + 8.89))
    ft = min([fds(1), fds(2)], key=lambda p: p[1]); fb_ = max([fds(1), fds(2)], key=lambda p: p[1])
    s.wire(x2, yb, x2, ft[1])
    s1c = b.P("Switch", "SW_SPST", "S1C", "service disc. pole C (closes R_DIS)", x2, fb_[1] + 10.16, angle=90, ref_at=(x2 + 2.54, fb_[1] + 8.89), val_at=(x2 + 2.54, fb_[1] + 11.43))
    kt = min([s1c(1), s1c(2)], key=lambda p: p[1]); kb = max([s1c(1), s1c(2)], key=lambda p: p[1])
    b.L(fb_, kt)
    rds = b.P("Device", "R", "R_DIS", "about 1.06 Ohm, 600 W peak", x2, kb[1] + 7.62, ref_at=(x2 + 2.54, kb[1] + 6.35), val_at=(x2 + 2.54, kb[1] + 8.89))
    rt = min([rds(1), rds(2)], key=lambda p: p[1]); rb_ = max([rds(1), rds(2)], key=lambda p: p[1])
    b.L(kb, rt)
    b.gnd("#GND9", rb_)

    # ---- indicator: BANK+ -> R_IND -> LED -> GND, threshold comparator U8: LED on while bank > 5 V
    x3 = 157.48
    u8 = b.P("Comparator", "LM393", "U8", "bank > 5 V", x3 + 25.4, yb + 25.4, ref_at=(x3 + 20.32, yb + 12.7), val_at=(x3 + 15.24, yb + 38.1))
    # divider R4/R5 from BANK+
    r4 = b.P("Device", "R", "R4", "top", x3, yb + 7.62, ref_at=(x3 + 2.54, yb + 6.35), val_at=(x3 + 2.54, yb + 8.89))
    r5 = b.P("Device", "R", "R5", "bottom", x3, yb + 22.86, ref_at=(x3 + 2.54, yb + 21.59), val_at=(x3 + 2.54, yb + 24.13))
    t4 = min([r4(1), r4(2)], key=lambda p: p[1]); b4 = max([r4(1), r4(2)], key=lambda p: p[1])
    t5 = min([r5(1), r5(2)], key=lambda p: p[1]); b5 = max([r5(1), r5(2)], key=lambda p: p[1])
    s.wire(x3, yb, x3, t4[1])
    b.L(b4, t5)
    b.gnd("#GND10", b5)
    ym = (b4[1] + t5[1]) / 2
    s.vbus(x3, b4[1], [ym], t5[1])
    # divider -> U8 '-' (pin 2, lower left); VREF_5V -> U8 '+' (pin 3, upper left):
    # open-collector output LOW (sinks LED current) while the bank is above 5 V
    p_minus = u8(2)
    p_plus = u8(3)
    xr = x3 + 7.62
    s.wire(x3, ym, xr, ym)
    s.wire(xr, ym, xr, p_minus[1])
    s.wire(xr, p_minus[1], p_minus[0], p_minus[1])
    s.label("VREF_5V", p_plus[0] - 10.16, p_plus[1], 180)
    s.wire(p_plus[0] - 10.16, p_plus[1], p_plus[0], p_plus[1])
    out = u8(1)
    # LED fed from VLOG through R6 into the open-collector output: lit while the output sinks (bank > 5 V)
    xv = out[0] + 12.7
    led = b.P("Device", "LED", "D_IND", "BANK NOT SAFE", xv, out[1], angle=270, ref_at=(xv + 2.54, out[1] - 1.27), val_at=(xv + 2.54, out[1] + 1.27))
    la = led(2); lk = led(1)          # angle 270: anode top, cathode bottom
    rl = b.P("Device", "R", "R6", "LED R", xv, la[1] - 7.62, ref_at=(xv + 2.54, la[1] - 8.89), val_at=(xv + 2.54, la[1] - 6.35))
    rt = min([rl(1), rl(2)], key=lambda p: p[1]); rb_ = max([rl(1), rl(2)], key=lambda p: p[1])
    b.L(rb_, la)
    s.label("VLOG", xv, rt[1] - 5.08, 90)
    s.wire(xv, rt[1] - 5.08, xv, rt[1])
    s.wire(lk[0], lk[1], lk[0], out[1]) if abs(lk[1] - out[1]) > 1e-6 else None
    s.wire(out[0], out[1], xv, out[1])

    # bank line across the three branches
    s.bus(yb, 20.32, [x1, x2, x3])

    # ---- service disconnect poles A (K1 coil loop) drawn as labelled switches
    xa = 261.62
    T("SERVICE DISCONNECT S1, POLE A (K1 coil loop)", xa - 15.24, yb - 7.62, 1.5)
    s1a = b.P("Switch", "SW_SPST", "S1A", "service disc. pole A", xa, yb + 7.62, angle=0, ref_at=(xa - 5.08, yb + 2.54), val_at=(xa - 10.16, yb + 12.7))
    pl = min([s1a(1), s1a(2)], key=lambda p: p[0]); pr = max([s1a(1), s1a(2)], key=lambda p: p[0])
    s.label("K1_COIL_LOOP_IN", pl[0] - 17.78, pl[1], 180)
    s.wire(pl[0] - 17.78, pl[1], pl[0], pl[1])
    s.label("K1_COIL_LOOP_OUT", pr[0] + 5.08, pr[1], 0)
    s.wire(pr[0], pr[1], pr[0] + 5.08, pr[1])
    T("Pole B is in the K3 coil loop (above). Pole C is S1C (left).", xa - 15.24, yb + 22.86, 1.27)
    T("Bleeder relay K_BL: coil powered from +B (through the K1 coil loop side), so it opens the bleeder while the pack feeds the bus and closes it when the battery is disconnected.", 15.24, yb + 55.88, 1.27)

def build():
    s = Sch("Unit-1 reserve-bank electronics (6S bus, one 10S supercap string)", "A1")
    s.n = 100
    b = B(s)
    power_path(s, b)
    control(s, b)
    discharge(s, b)
    return s

if __name__ == "__main__":
    s = build()
    open(os.path.join(HERE, "reserve_bank.kicad_sch"), "w").write(s.dumps())
    print("written")
