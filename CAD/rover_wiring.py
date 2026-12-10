#!/usr/bin/env python3
"""Draws Images/mars_wiring_diagram.svg and .png - the NAFSAN MARS R1 wiring diagram.

Same style as the NAFSAN ROBOTICS R1 / SPIDER V1 diagrams: boards drawn to scale with their pins in
their real places, jumper wires with black Dupont plugs, 3-wire servo cables (brown / red / orange),
copper ends = bare wire in a screw terminal, grey dots = soldered joints.

Run:  python rover_wiring.py      (the PNG needs Chrome or Edge, the SVG does not)
"""
import math
import os
import subprocess

import wiring_parts as wp

wp.DY = 0
from wiring_parts import (BG, BK, BR, C, GD, Ln, Part, R, RD, battery, darker, e, hc05,  # noqa: E402
                          l298n, led, male_pins, resistor, rocker, sr04, svg, text, tt_motor, uno, wire)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_SVG = os.path.join(ROOT, "Images", "mars_wiring_diagram.svg")
OUT_PNG = os.path.join(ROOT, "Images", "mars_wiring_diagram.png")
CHROME = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
          r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
          r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]
W, H = 2330, 1800

BAT, V5, GND = "#d32f2f", "#fb8c00", "#263238"
SV_G, SV_V, SV_S = "#6d4c41", "#e53935", "#ff9800"
COL = dict(ENA="#fdd835", IN1="#43a047", IN2="#1e88e5", IN3="#8e24aa", IN4="#00acc1", ENB="#c0ca33")
TX, RX, TRIG, ECHO, BUZ, HEAD = "#00897b", "#d81b60", "#3949ab", "#26a69a", "#8d6e63", "#fafafa"
R1K, R2K, R220 = [BR, BK, RD, GD], [RD, BK, RD, GD], [RD, RD, BR, GD]
ORANGE = "#d84315"


def label(x, y, title, sub=None, anchor="middle", col="#263238", size=17):
    text(x, y, title, size, anchor, "bold", col)
    if sub:
        text(x, y + 19, sub, 13, anchor, "normal", "#546e7a")


def tag(x, y, s, col, fg="#fff"):
    wd = 8 + 7.2 * len(s)
    e(f'<rect x="{x - wd / 2:.1f}" y="{y - 9}" width="{wd:.1f}" height="18" rx="9" fill="{col}" '
      f'stroke="#fff" stroke-width="1.5"/>')
    text(x, y + 0.5, s, 11.5, "middle", "bold", fg)


def joint(x, y):
    e(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="#cfd8dc" stroke="#546e7a" stroke-width="1.6"/>')


def offset_path(pts, d):
    """Parallel copy of a polyline, d px to the left of the direction of travel (mitred corners)."""
    out = []
    n = len(pts)
    for i in range(n):
        segs = []
        if i > 0:
            segs.append((pts[i - 1], pts[i]))
        if i < n - 1:
            segs.append((pts[i], pts[i + 1]))
        nrm = []
        for (x0, y0), (x1, y1) in segs:
            L = math.hypot(x1 - x0, y1 - y0) or 1
            nrm.append(((y1 - y0) / L, -(x1 - x0) / L))
        if len(nrm) == 1:
            nx, ny = nrm[0]
            out.append((pts[i][0] + nx * d, pts[i][1] + ny * d))
        else:
            (ax, ay), (bx, by) = nrm
            mx, my = ax + bx, ay + by
            k = d / max(1e-9, (mx * ax + my * ay))
            out.append((pts[i][0] + mx * k, pts[i][1] + my * k))
    return out


# ====================================================================== extra parts
def sg90(P, name, colour="#1565c0"):
    """SG90 / MG90S seen from the horn side: shaft at (0, 0), case towards +v, cable out of the +v end."""
    P.open()
    R(-6.1, -10.7, 12.2, 32.4, colour, 1.0, "#0d3c78", 0.3)
    for v in (-8.4, 19.4):
        C(0, v, 1.0, BG, "#0d3c78", 0.2)
    R(-6.1, -5.9, 12.2, 22.8, colour, 0.8, "#0d3c78", 0.3)
    C(0, 0, 5.9, colour, "#0d47a1", 0.3)
    C(-0.2, 7.0, 2.6, colour, "#0d47a1", 0.25)
    e('<path d="M-2.9,0 L-2.0,-15 A2,2 0 0 1 2.0,-15 L2.9,0 Z" fill="#fafafa" stroke="#9e9e9e" stroke-width="0.25"/>')
    C(0, 0, 3.6, "#fafafa", "#9e9e9e", 0.25)
    C(0, 0, 1.0, "#9e9e9e")
    P.close()
    P.silk(0, 12.5, name, 1.9, "#e3f2fd")
    P.cable = P.pt(0, 22.0)


def buck(P):
    """5 V 3 A buck converter, 43 x 21 mm. Pins: IN+, IN- (left), OUT-, OUT+ (right)."""
    P.open()
    R(0, 0, 43, 21, "url(#gBuck)", 1.0, "#1b5e20", 0.3)
    R(14, 4.5, 12, 12, "#1f1f1f", 0.8)
    for i in range(8):
        Ln(15.5 + i * 1.3, 6, 15.5 + i * 1.3, 15, "#616161", 0.35)
    R(29, 5.5, 5, 6, "#1d1d1d", 0.3)
    R(6, 11.5, 4.5, 6, "#1565c0", 0.4)
    C(8.25, 14.5, 1.4, "#d4a017", "#8d6e00", 0.2)
    for u, v in ((2.2, 4), (2.2, 17), (40.8, 4), (40.8, 17)):
        C(u, v, 1.6, "#cfd8dc", "#78909c", 0.25)
        C(u, v, 0.7, "#90a4ae")
    P.close()
    P.silk(4.6, 4.0, "IN+", 1.5, "#ffffff", "start")
    P.silk(4.6, 17.0, "IN−", 1.5, "#ffffff", "start")
    P.silk(38.4, 4.0, "OUT+", 1.5, "#ffffff", "end")
    P.silk(38.4, 17.0, "OUT−", 1.5, "#ffffff", "end")
    P.silk(21.5, 19.3, "set to 5.0–5.2 V", 1.25, "#c8e6c9", "middle", "normal")
    P.pin = {"IN+": P.pt(2.2, 4), "IN-": P.pt(2.2, 17), "OUT+": P.pt(40.8, 4), "OUT-": P.pt(40.8, 17)}


def servo_board(x0, y0, cols, pitch):
    """Small perfboard: per servo a 1-pin signal input (jumper from the Uno) above a 3-pin S/V/G plug header.
    All V pins joined by a red trace, all G pins by a black trace. Returns dict of pin points."""
    ys = {"in": y0 + 18, "S": y0 + 44, "V": y0 + 60, "G": y0 + 76}
    xa, xb = min(cols) - 46, max(cols) + 46
    e(f'<rect x="{xa:.1f}" y="{y0}" width="{xb - xa:.1f}" height="96" rx="5" fill="#c8a165" stroke="#8d6e3f" '
      f'stroke-width="1.5"/>')
    for gx in range(int(xa) + 8, int(xb) - 4, 10):            # perfboard holes
        for gy in range(y0 + 8, y0 + 92, 10):
            e(f'<circle cx="{gx}" cy="{gy}" r="1.6" fill="#a7824c"/>')
    # traces (drawn on top, like solder bridges)
    e(f'<line x1="{xa + 10:.1f}" y1="{ys["V"]}" x2="{xb - 10:.1f}" y2="{ys["V"]}" stroke="#e53935" stroke-width="5" '
      f'stroke-linecap="round" opacity=".85"/>')
    e(f'<line x1="{xa + 10:.1f}" y1="{ys["G"]}" x2="{xb - 10:.1f}" y2="{ys["G"]}" stroke="#37474f" stroke-width="5" '
      f'stroke-linecap="round" opacity=".85"/>')
    for x in cols:
        e(f'<line x1="{x}" y1="{ys["in"]}" x2="{x}" y2="{ys["S"]}" stroke="#ff9800" stroke-width="4" opacity=".85"/>')
    for x in cols:
        for r in ("in", "S", "V", "G"):
            e(f'<rect x="{x - 5}" y="{ys[r] - 5}" width="10" height="10" fill="#1b1b1b"/>')
            e(f'<rect x="{x - 2}" y="{ys[r] - 2}" width="4" height="4" fill="#ffca28"/>')
    for r in ("S", "V", "G"):
        text(xa + 8, ys[r], r, 12, "start", "bold", "#4e342e")
    text(xb - 8, ys["V"], "+5 V", 12, "end", "bold", "#b71c1c")
    text(xb - 8, ys["G"], "GND", 12, "end", "bold", "#263238")
    return {"x": cols, "y": ys, "xa": xa, "xb": xb}


def servo_plug(x, ys):
    """Black servo plug on the S/V/G pins of one column, contacts in the wire colours."""
    e(f'<rect x="{x - 8}" y="{ys["S"] - 9}" width="16" height="{ys["G"] - ys["S"] + 18}" rx="2.5" fill="#111" '
      f'stroke="#b0bec5" stroke-width="1.4"/>')
    for r, c in (("S", SV_S), ("V", SV_V), ("G", SV_G)):
        e(f'<rect x="{x - 5}" y="{ys[r] - 4}" width="10" height="8" rx="1.5" fill="{c}" stroke="#000" stroke-width="0.8"/>')


def buzzer_down(x, y):
    """Passive buzzer seen from above, legs down. Returns (+ leg end, - leg end)."""
    e(f'<path d="M{x - 8},{y + 20} V{y + 40}" stroke="#9e9e9e" stroke-width="2.6"/>')
    e(f'<path d="M{x + 8},{y + 20} V{y + 40}" stroke="#9e9e9e" stroke-width="2.6"/>')
    e(f'<circle cx="{x}" cy="{y}" r="25" fill="url(#gBlack)" stroke="#000"/>')
    e(f'<circle cx="{x}" cy="{y}" r="17" fill="none" stroke="#3a3a3a" stroke-width="2"/>')
    e(f'<circle cx="{x}" cy="{y}" r="4" fill="#0a0a0a"/>')
    text(x - 12, y + 12, "+", 13, "middle", "bold", "#ddd")
    return (x - 8, y + 40), (x + 8, y + 40)


EXTRA_DEFS = """<defs>
<linearGradient id="gBuck" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#43a047"/><stop offset="1" stop-color="#1b5e20"/></linearGradient>
</defs>"""


# ====================================================================== panels
def rover_map(x0, y0, w, h):
    e(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="10" fill="#ffffff" stroke="#cfd8dc" stroke-width="2"/>')
    text(x0 + 20, y0 + 26, "WHICH WHEEL IS WHICH", 17, "start", "bold", ORANGE)
    text(x0 + 20, y0 + 48, "rover seen from above, front at the top", 13, "start", "normal", "#546e7a")
    cx, cy = x0 + w / 2, y0 + h / 2 + 10
    e(f'<path d="M{cx},{y0 + 66} l-9,14 h18 z" fill="{ORANGE}"/>')
    text(cx, y0 + 92, "FRONT", 12, "middle", "bold", ORANGE)
    e(f'<rect x="{cx - 40}" y="{cy - 90}" width="80" height="180" rx="10" fill="#eceff1" stroke="#78909c" stroke-width="2"/>')
    text(cx, cy - 8, "NAFSAN", 12, "middle", "bold", "#455a64")
    text(cx, cy + 10, "MARS R1", 12, "middle", "bold", "#455a64")
    wheels = {"FL": (-1, -1, "A0", "OUT1/2"), "ML": (-1, 0, None, "OUT1/2"), "RL": (-1, 1, "A2", "OUT1/2"),
              "FR": (1, -1, "A1", "OUT3/4"), "MR": (1, 0, None, "OUT3/4"), "RR": (1, 1, "A3", "OUT3/4")}
    for k, (sx, sy, pin, out) in wheels.items():
        wx, wy = cx + sx * 70, cy + sy * 100
        e(f'<rect x="{wx - 13}" y="{wy - 24}" width="26" height="48" rx="6" fill="#90a4ae" stroke="#455a64" stroke-width="2"/>')
        text(wx, wy, k, 12, "middle", "bold", "#fff")
        tx = wx + sx * 22
        anc = "start" if sx > 0 else "end"
        text(tx, wy - 8, f"{out}", 12, anc, "normal", "#37474f")
        if pin:
            text(tx, wy + 9, f"servo {pin}", 12, anc, "bold", "#1565c0")
    e(f'<circle cx="{cx + 20}" cy="{cy - 62}" r="10" fill="#fafafa" stroke="#546e7a" stroke-width="2"/>')
    text(cx + 20, cy - 40, "mast", 11, "middle", "bold", "#37474f")
    text(x0 + 20, y0 + h - 38, "Mast: PAN servo A4, TILT servo A5.", 13, "start", "normal", "#37474f")
    text(x0 + 20, y0 + h - 18, "Motors: the 3 of one side run together.", 13, "start", "normal", "#37474f")


def legend(x0, y0, w, h):
    e(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="10" fill="#ffffff" stroke="#cfd8dc" stroke-width="2"/>')
    text(x0 + 20, y0 + 28, "WIRE COLOURS", 17, "start", "bold", ORANGE)
    rows = [(BAT, "7.4 V battery + (after the switch)"), (GND, "GND / battery –"),
            (V5, "5 V from the buck converter"), (SV_S, "servo signal (orange) → A0 … A5"),
            (COL["ENA"], "ENA ← D6 (PWM, left)"), (COL["ENB"], "ENB ← D5 (PWM, right)"),
            (COL["IN1"], "IN1 ← D10,  IN2 ← D9"), (COL["IN3"], "IN3 ← D8,  IN4 ← D7"),
            (TX, "HC-05 TXD → D0 (RX)"), (RX, "HC-05 RXD ← D1 (TX), via divider"),
            (TRIG, "HC-SR04 TRIG ← D11"), (ECHO, "HC-SR04 ECHO → D12"),
            (BUZ, "buzzer + ← D3"), (HEAD, "headlights ← D4 (220 Ω)")]
    half = (len(rows) + 1) // 2
    for i, (c, s) in enumerate(rows):
        x = x0 + 22 + (i // half) * (w / 2 - 6)
        y = y0 + 60 + (i % half) * 28
        edge = "#9e9e9e" if c == HEAD else darker(c)
        e(f'<line x1="{x}" y1="{y}" x2="{x + 38}" y2="{y}" stroke="{edge}" stroke-width="7" stroke-linecap="round"/>')
        e(f'<line x1="{x}" y1="{y}" x2="{x + 38}" y2="{y}" stroke="{c}" stroke-width="4" stroke-linecap="round"/>')
        text(x + 50, y, s, 13.5, "start", "normal", "#37474f")


def notes(x0, y0, w, h):
    e(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="10" fill="#ffffff" stroke="#cfd8dc" stroke-width="2"/>')
    text(x0 + 20, y0 + 28, "IMPORTANT", 17, "start", "bold", ORANGE)
    lines = ["1. Set the buck converter to 5.0–5.2 V with a multimeter BEFORE you connect the servos.",
             "    It powers only the 6 servos, HC-05 and headlights. The Uno runs from VIN (7.4 V).",
             "2. On the L298N pull off the ENA and ENB jumpers (D6 / D5 set the speed); leave 5V-EN on.",
             "3. Each side: the 3 motors in parallel, all red wires in OUT1 (OUT3), all black in OUT2",
             "    (OUT4). A side drives backwards? Swap its two wires, or set INVERT_LEFT / RIGHT.",
             "4. HC-05 RXD takes 3.3 V only: always use the 1 kΩ / 2 kΩ divider. Unplug the HC-05",
             "    TXD wire while uploading (D0 / D1 are the USB serial pins).",
             "5. All grounds are joined: battery –, L298N GND, Uno GND, buck OUT– and the servo board.",
             "6. Grey dots = wires soldered together (heat-shrink!). Crossing wires are NOT connected.",
             "7. Servo plugs: brown on G, red on V(+5 V), orange on S. Pins in yellow on the Uno are used."]
    for i, s in enumerate(lines):
        text(x0 + 20, y0 + 58 + i * 23, s, 13.2, "start", "normal", "#37474f")


# ====================================================================== page
def build():
    e(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    e(wp.DEFS)
    e(EXTRA_DEFS)
    e(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
    e('<g transform="translate(30,0)">')
    text(10, 38, "NAFSAN MARS R1 — Wiring Diagram", 30, "start", "bold", ORANGE)
    text(10, 70, "Parts drawn from above, pins in their real places · black plugs = Dupont jumper on a header pin · "
         "copper ends = bare wire in a screw terminal · grey dots = wires soldered together", 15, "start", "normal",
         "#546e7a")

    # ------------------------------------------------------------------ L298N + 6 motors
    L = Part(430, 170, 8)
    l298n(L)
    label(602, 108, "L298N motor driver", "ENA + ENB jumpers OFF · 5V-EN jumper ON")
    lp = L.pin
    for side, xs, flip, outs, name in (("LEFT", 30, False, ("OUT1", "OUT2"), "LEFT"),
                                       ("RIGHT", 1140, True, ("OUT3", "OUT4"), "RIGHT")):
        for i, pos in enumerate(("FRONT", "MIDDLE", "REAR")):
            y = 120 + i * 128
            M = Part(xs, y, 3.4, flip=flip)
            tt_motor(M)
            mx = xs + (-1 if flip else 1) * 110
            text(mx, y + 95, f"{name} {pos} motor", 13, "middle", "bold", "#37474f")
            p, m = M.pin["+"], M.pin["-"]
            op, om = lp[outs[0]], lp[outs[1]]
            s = 1 if not flip else -1
            bx_p = op[0] - s * (46 - i * 12)
            bx_m = om[0] - s * (22 - i * 6)
            wire([p, (bx_p, p[1]), (bx_p, op[1] - 3 + i * 3), (op[0], op[1] - 3 + i * 3)], BAT, None, "bare", 3.4)
            wire([m, (bx_m, m[1]), (bx_m, om[1] - 3 + i * 3), (om[0], om[1] - 3 + i * 3)], GND, None, "bare", 3.4)

    # ------------------------------------------------------------------ Arduino Uno
    U = Part(760, 830, 9)
    uno(U)
    up = U.pin
    top = up["D0"][1]                    # 852.9 - wires leave the top header pins upwards
    bot = up["A0"][1]

    # L298N logic header -> D5 .. D10 (ENA crosses the 4 IN wires: PWM is only free on D5 / D6)
    logic = [("ENA", "D6", 760), ("IN1", "D10", 735), ("IN2", "D9", 720), ("IN3", "D8", 705),
             ("IN4", "D7", 690), ("ENB", "D5", 675)]
    for n, pin, lv in logic:
        a = lp[n]
        b = up[pin]
        wire([a, (a[0], lv), (b[0], lv), b], COL[n], "dup", "dup", 4.2)

    # ------------------------------------------------------------------ HC-SR04 (left): VCC from the L298N 5V,
    # TRIG D11, ECHO D12, GND from the Uno GND pin next to D13
    S = Part(250, 860, 6, rot=-90, flip=True)
    sr04(S)
    label(240, 1150, "HC-SR04 (in the mast head)", "4-wire cable up the mast")
    sq = S.pin
    wire([lp["5V"], (lp["5V"][0], 610), (380, 610), (380, sq["VCC"][1]), sq["VCC"]], V5, "bare", "dup", 4.2)
    wire([up["D11"], (up["D11"][0], 790), (410, 790), (410, sq["TRIG"][1]), sq["TRIG"]], TRIG, "dup", "dup", 4.2)
    wire([up["D12"], (up["D12"][0], 805), (425, 805), (425, sq["ECHO"][1]), sq["ECHO"]], ECHO, "dup", "dup", 4.2)
    wire([up["GNDt"], (up["GNDt"][0], 820), (440, 820), (440, sq["GND"][1]), sq["GND"]], GND, "dup", "dup", 4.2)

    # ------------------------------------------------------------------ servo power board + 6 servos (A0..A5)
    cols = [1040 + i * 84 for i in range(6)]
    SB = servo_board(1040 - 0, 1395, cols, 84)
    sy = SB["y"]
    label(SB["xa"] - 12, 1420, "servo power", None, "end", "#4e342e", 14)
    label(SB["xa"] - 12, 1438, "board", None, "end", "#4e342e", 14)
    lv_left = {"A0": 1314, "A1": 1328, "A2": 1342}
    lv_right = {"A5": 1314, "A4": 1328, "A3": 1342}
    for i, pin in enumerate(["A0", "A1", "A2", "A3", "A4", "A5"]):
        a = up[pin]
        lv = lv_left.get(pin, lv_right.get(pin))
        wire([a, (a[0], lv), (cols[i], lv), (cols[i], sy["in"])], SV_S, "dup", "dup", 4.0)
    names = [("FL", "steer"), ("FR", "steer"), ("RL", "steer"), ("RR", "steer"), ("PAN", "mast"), ("TILT", "mast")]
    for i, (nm, kind) in enumerate(names):
        x = cols[i]
        Sv = Part(x, 1660, 3.5, rot=180)
        sg90(Sv, "MG90S" if kind == "steer" else "SG90", "#263238" if kind == "steer" else "#1565c0")
        cx_, cy_ = Sv.cable
        path = [(x, sy["G"] + 10), (x, cy_)]
        for d, c in ((-6.0, SV_S), (0.0, SV_V), (6.0, SV_G)):
            wire(offset_path(path, d), c, None, None, 3.6, 8)
        servo_plug(x, sy)
        text(x, 1742, nm, 14, "middle", "bold", "#263238")
        text(x, 1760, f"{'steering' if kind == 'steer' else kind} · A{i}", 11.5, "middle", "normal", "#546e7a")

    # ------------------------------------------------------------------ power
    BT = Part(40, 1520, 4.5)
    battery(BT)
    label(213, 1730, "Battery holder 2 × 18650 (7.4 V)", "under the body, velcro")
    bp, bm = (386, 1538), (386, 1640)
    sw_top, sw_bot = rocker(560, 1590)
    label(540, 1506, "deck switch", None, "end", "#263238", 14)
    BK_ = Part(700, 1585, 5)
    buck(BK_)
    label(808, 1712, "5 V 3 A buck converter", "MP1584 / XL4015 / UBEC", "middle", "#263238", 15)
    bk = BK_.pin
    # battery + -> switch -> J+ ; battery - -> J-
    wire([bp, (470, bp[1]), (470, 1690), (sw_bot[0], 1690), sw_bot], BAT, None, "solder")
    jx_p, jy_p = 640, 1470
    wire([sw_top, (sw_top[0], jy_p), (jx_p, jy_p)], BAT, "solder", None)
    joint(jx_p, jy_p)
    jx_m, jy_m = 660, 1500
    wire([bm, (420, bm[1]), (420, 1760), (jx_m, 1760), (jx_m, jy_m)], GND, None, None)
    joint(jx_m, jy_m)
    tag(500, 1690, "7.4 V", BAT)
    # J+ -> L298N 12V, Uno VIN, buck IN+ ; J- -> L298N GND, Uno GND, buck IN-
    wire([(jx_p, jy_p), (20, jy_p), (20, 560), (lp["12V"][0], 560), lp["12V"]], BAT, None, "bare")
    wire([(jx_m, jy_m), (8, jy_m), (8, 575), (lp["GND"][0], 575), lp["GND"]], GND, None, "bare")
    tag(20, 1050, "7.4 V", BAT)
    tag(8, 1110, "GND", GND)
    wire([(jx_p, jy_p), (jx_p, 1300), (up["VIN"][0], 1300), up["VIN"]], BAT, None, "dup")
    wire([(jx_m, jy_m), (jx_m + 20, jy_m), (jx_m + 20, 1286), (up["GND2"][0], 1286), up["GND2"]], GND, None, "dup")
    tag(880, 1300, "7.4 V → VIN", BAT)
    wire([(jx_p, jy_p), (jx_p, bk["IN+"][1]), bk["IN+"]], BAT, None, "solder")
    wire([(jx_m, jy_m), (jx_m, bk["IN-"][1]), bk["IN-"]], GND, None, "solder")
    # buck OUT -> servo board rails
    wire([bk["OUT+"], (960, bk["OUT+"][1]), (960, sy["V"]), (SB["xa"] + 6, sy["V"])], V5, "solder", "solder")
    wire([bk["OUT-"], (975, bk["OUT-"][1]), (975, sy["G"]), (SB["xa"] + 6, sy["G"])], GND, "solder", "solder")

    # ------------------------------------------------------------------ HC-05 (right of the Uno): D0 / D1
    HB = Part(1540, 900, 7)
    hc05(HB)
    label(1670, 1035, "HC-05 Bluetooth", "pair with PIN 1234")
    hp = HB.pin
    xd1, xd0 = up["D1"][0], up["D0"][0]
    wire([up["D1"], (xd1, 790), (1472, 790), (1472, hp["RXD"][1]), hp["RXD"]], RX, "dup", "dup", 4.2)
    resistor(1420, 790 - wp.DY, True, R1K)
    text(1420, 772, "1 kΩ", 11.5, "middle", "bold", "#5d4037")
    wire([up["D0"], (xd0, 810), (1456, 810), (1456, hp["TXD"][1]), hp["TXD"]], TX, "dup", "dup", 4.2)
    # divider 2k from RXD to GND (crosses the TXD wire)
    joint(1472, 840)
    wire([(1472, 840), (1495, 840), (1495, hp["GND"][1] + 0.01)], GND, None, None, 3.4)
    resistor(1495, 878 - 30, False, R2K)
    text(1513, 846, "2 kΩ", 11.5, "start", "bold", "#5d4037")
    # HC-05 power from the servo board rails (right end)
    xb = SB["xb"]
    wire([(xb - 6, sy["V"]), (1520, sy["V"]), (1520, 1110), (1440, 1110), (1440, hp["VCC"][1]), hp["VCC"]], V5,
         "solder", "dup", 4.2)
    wire([(xb - 6, sy["G"]), (1535, sy["G"]), (1535, 1090), (1424, 1090), (1424, hp["GND"][1]), hp["GND"]], GND,
         "solder", "dup", 4.2)

    # ------------------------------------------------------------------ headlights D4 (left), buzzer D3 (right)
    an1, ca1 = led(1400, 230, "white")
    an2, ca2 = led(1480, 230, "white", mirror=True)
    label(1370, 250, "headlights", "2 white LEDs", "end", "#263238", 14)
    text(1370, 288, "+ 220 Ω (optional)", 13, "end", "normal", "#546e7a")
    wire([an1, (an1[0], 345), (an2[0], 345), an2], HEAD, None, None, 3.6)
    joint(1440, 345)
    wire([(1440, 345), (1440, 630), (up["D4"][0], 630), up["D4"]], HEAD, None, "dup", 3.8)
    resistor(1440, 420, False, R220)
    text(1456, 420, "220 Ω", 11.5, "start", "bold", "#5d4037")
    wire([ca1, (ca1[0], 312), (ca2[0], 312), ca2], GND, None, None, 3.6)
    joint(1440, 312)
    bx_, by_ = 1700, 380
    bpp, bmm = buzzer_down(bx_, by_)
    label(bx_, by_ - 50, "buzzer", "passive (optional)", "middle", "#263238", 14)
    wire([bpp, (bpp[0], 650), (up["D3"][0], 650), up["D3"]], BUZ, None, "dup", 4.0)
    # ground trunk: LEDs + buzzer -> right edge -> HC-05 GND wire
    wire([(1440, 312), (1440, 160), (2240, 160), (2240, 1090), (1535, 1090)], GND, None, None, 3.8)
    wire([bmm, (bmm[0], 470), (2240, 470)], GND, None, None, 3.8)
    joint(2240, 470)
    joint(1535, 1090)
    tag(2240, 800, "GND", GND)

    # ------------------------------------------------------------------ panels
    rover_map(1830, 560, 395, 500)
    legend(1560, 1140, 720, 282)
    notes(1560, 1440, 720, 296)
    e("</g>")
    e("</svg>")


def main():
    build()
    with open(OUT_SVG, "w", encoding="utf-8") as f:
        f.write("\n".join(svg))
    print("wrote", OUT_SVG)
    exe = next((c for c in CHROME if os.path.exists(c)), None)
    if not exe:
        print("(no Chrome/Edge found - PNG not updated)")
        return
    html = os.path.join(ROOT, "Images", "_wiring.html")
    with open(html, "w", encoding="utf-8") as f:
        f.write(f"<html><body style='margin:0'><img src='{os.path.basename(OUT_SVG)}' width='{W}' height='{H}'>"
                "</body></html>")
    tmp = os.path.join(ROOT, "Images", "_wiring_full.png")
    subprocess.run([exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    "--allow-file-access-from-files", f"--window-size={W + 40},{H + 200}",
                    f"--screenshot={tmp}", "file:///" + html.replace("\\", "/")],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    from PIL import Image
    Image.open(tmp).crop((0, 0, W, H)).convert("RGB").save(OUT_PNG, optimize=True)
    os.remove(tmp)
    os.remove(html)
    print("wrote", OUT_PNG)


if __name__ == "__main__":
    main()
