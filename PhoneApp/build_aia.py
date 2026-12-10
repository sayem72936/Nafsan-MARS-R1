#!/usr/bin/env python3
"""Builds NafsanMars_Controller.aia - an MIT App Inventor project (Android) for NAFSAN MARS R1.

Import it at https://ai2.appinventor.mit.edu  ->  Projects -> Import project (.aia)
Then Build -> Android App (.apk) and install it on the phone.

The app sends the single-character commands of Arduino/NafsanMarsR1/NafsanMarsR1.ino over
Bluetooth (HC-05, 9600 baud, PIN 1234). Drive buttons drive while held and stop when released;
the held command is repeated every 200 ms so the rover's connection-lost failsafe stays happy.
On connect the app sends '#' (smart-app hello), after which the rover reports the sonar
distance as "D<cm>" lines, shown at the top of the screen.

Run: python build_aia.py   ->  NafsanMars_Controller.aia
"""
import json
import os
import re
import xml.dom.minidom
import zipfile
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = "NafsanMars_Controller"

RUST, DARKBG, PANEL, RED, CYAN, GREY, WHITE, SAND, GOLD = (
    "&HFFC1440E", "&HFF1A1210", "&HFF3A2A24", "&HFFD50000", "&HFF00B8D4", "&HFF4E4440", "&HFFFFFFFF",
    "&HFF8D6E63", "&HFFB8860B")
SUBTLE = "&HFFBCAAA4"

_uuid = [1000]


def comp(ctype, name, version, **props):
    _uuid[0] += 7919
    d = {"$Name": name, "$Type": ctype, "$Version": str(version), "Uuid": str(_uuid[0])}
    d.update({k: str(v) for k, v in props.items()})
    return d


def button(name, text, color=RUST, width=-1030, height=80, size=28, **kw):
    return comp("Button", name, 6, Text=text, BackgroundColor=color, TextColor=WHITE, FontBold="True",
                FontSize=size, Shape=1, Width=width, Height=height, **kw)


def hrow(name, children, **kw):
    d = comp("HorizontalArrangement", name, 3, AlignHorizontal=3, AlignVertical=2, Width=-2, **kw)
    d["$Components"] = children
    return d


def label(name, text, size=14, color=WHITE, bold=False, **kw):
    p = dict(Text=text, FontSize=size, TextColor=color, TextAlignment=1, Width=-2)
    if bold:
        p["FontBold"] = "True"
    p.update(kw)
    return comp("Label", name, 4, **p)


def gap(name, h=10):
    return comp("Label", name, 4, Height=h, Width=-2, Text="")


def spacer(name, w=6):
    return comp("Label", name, 4, Width=w, Text="")


# name, text, command, colour.  Held buttons: drive while pressed.
DPAD = [
    [("btnFL", "↖", "G", PANEL), ("btnF", "▲", "F", RUST), ("btnFR", "↗", "I", PANEL)],
    [("btnL", "⟲", "L", RUST), ("btnStop", "■", "S", RED), ("btnR", "⟳", "R", RUST)],
    [("btnBL", "↙", "H", PANEL), ("btnB", "▼", "B", RUST), ("btnBR", "↘", "J", PANEL)],
]
HOLD = [b for row in DPAD for b in row if b[2] != "S"]
# one-shot buttons: name, text, command, status text (None = no status change)
MAST = [("btnPanL", "◀ LOOK", "P", None), ("btnCentre", "CENTRE", "N", None), ("btnPanR", "LOOK ▶", "O", None),
        ("btnTiltU", "LOOK ▲", "U", None), ("btnPano", "PANORAMA", "K", "Panorama scan"),
        ("btnTiltD", "LOOK ▼", "u", None)]
MODES = [("btnManual", "MANUAL", "M", "Manual"), ("btnExplore", "AUTO EXPLORE", "A", "Auto explore (sonar)"),
         ("btnCal", "CALIBRATE", "C", "Calibrate: all servos at 90°")]
ONESHOT = MAST + MODES


def build_scm():
    comps = [
        label("lblTitle", "NAFSAN MARS R1", 28, RUST, True),
        label("lblSub", "6-wheel rocker-bogie rover", 13, SUBTLE),
        gap("gap1", 6),
        hrow("rowConn", [
            comp("ListPicker", "lpConnect", 9, Text="CONNECT", BackgroundColor=CYAN, TextColor=WHITE,
                 FontBold="True", FontSize=16, Shape=1, Width=-1046, Height=50,
                 Title="Pick your HC-05 (PIN 1234)"),
            spacer("sp0", 10),
            button("btnDisconnect", "DISCONNECT", GREY, -1046, 50, 16),
        ]),
        label("lblStatus", "● Not connected", 15, "&HFFFF5252", True),
        label("lblTele", "Sonar -- cm", 18, CYAN, True),
        gap("gap2", 8),
    ]
    for i, row in enumerate(DPAD):
        kids = []
        for j, (n, t, _c, col) in enumerate(row):
            kids.append(button(n, t, col, -1028, 78, 30))
            if j < 2:
                kids.append(spacer(f"sp{i}{j}", 8))
        comps.append(hrow(f"rowPad{i}", kids))
        comps.append(gap(f"gapPad{i}", 7))
    comps += [
        hrow("rowSpeed", [label("lblSpeed", "Speed: 7", 15, WHITE, True, Width=-1060),
                          button("btnTurbo", "MAX", GOLD, -1030, 44, 13)]),
        comp("Slider", "sldSpeed", 2, MinValue=1, MaxValue=10, ThumbPosition=7, Width=-1090,
             ColorLeft=RUST, ColorRight=GREY),
        gap("gap4", 6),
        label("lblMast", "MAST CAMERA HEAD", 12, SUBTLE, True),
        hrow("rowMast1", [button("btnPanL", "◀ LOOK", SAND, -1031, 50, 13), spacer("spm1"),
                          button("btnCentre", "CENTRE", SAND, -1031, 50, 13), spacer("spm2"),
                          button("btnPanR", "LOOK ▶", SAND, -1031, 50, 13)]),
        gap("gap5", 6),
        hrow("rowMast2", [button("btnTiltU", "LOOK ▲", SAND, -1031, 50, 13), spacer("spm3"),
                          button("btnPano", "PANORAMA", SAND, -1031, 50, 13), spacer("spm4"),
                          button("btnTiltD", "LOOK ▼", SAND, -1031, 50, 13)]),
        gap("gap6", 8),
        hrow("rowExtras", [button("btnLights", "LIGHTS: OFF", PANEL, -1031, 52, 13), spacer("spx1"),
                           button("btnHorn", "HORN", PANEL, -1031, 52, 13), spacer("spx2"),
                           button("btnAllStop", "ALL STOP", RED, -1031, 52, 13)]),
        gap("gap7", 6),
        hrow("rowModes", [button("btnManual", "MANUAL", GREY, -1031, 50, 13), spacer("spo1"),
                          button("btnExplore", "AUTO EXPLORE", GREY, -1031, 50, 12), spacer("spo2"),
                          button("btnCal", "CALIBRATE", GREY, -1031, 50, 12)]),
        label("lblMode", "Mode: Manual", 14, SUBTLE),
        comp("BluetoothClient", "BluetoothClient1", 5, DelimiterByte=10),
        comp("Clock", "Clock1", 3, TimerInterval=200),
    ]
    form = comp("Form", "Screen1", 27, AppName=PROJ, Title="NAFSAN MARS R1", BackgroundColor=DARKBG,
                AlignHorizontal=3, Scrollable="True", ScreenOrientation="portrait", Sizing="Responsive",
                VersionName="1.0", PrimaryColor=RUST, PrimaryColorDark="&HFF8E2F08", AccentColor=CYAN,
                Theme="AppTheme", ShowListsAsJson="True")
    form["Uuid"] = "0"
    form["$Components"] = comps
    data = {"authURL": ["ai2.appinventor.mit.edu"], "YaVersion": "208", "Source": "Form", "Properties": form}
    return "#|\n$JSON\n" + json.dumps(data, ensure_ascii=True) + "\n|#"


# ---------------------------------------------------------------- blocks
def text(t):
    return f'<block type="text"><field name="TEXT">{escape(t)}</field></block>'


def num(n):
    return f'<block type="math_number"><field name="NUM">{n}</field></block>'


def boolean(b):
    return f'<block type="logic_boolean"><field name="BOOL">{"TRUE" if b else "FALSE"}</field></block>'


def nxt(stmts):
    if not stmts:
        return ""
    head, rest = stmts[0], stmts[1:]
    if rest:
        head = head[: -len("</block>")] + f"<next>{nxt(rest)}</next></block>"
    return head


def event(ctype, inst, ev, body, x=0, y=0):
    return (f'<block type="component_event" x="{x}" y="{y}"><mutation component_type="{ctype}" '
            f'is_generic="false" instance_name="{inst}" event_name="{ev}"></mutation>'
            f'<field name="COMPONENT_SELECTOR">{inst}</field>'
            f'<statement name="DO">{nxt(body)}</statement></block>')


def setp(ctype, inst, prop, value):
    return (f'<block type="component_set_get"><mutation component_type="{ctype}" set_or_get="set" '
            f'property_name="{prop}" is_generic="false" instance_name="{inst}"></mutation>'
            f'<field name="COMPONENT_SELECTOR">{inst}</field><field name="PROP">{prop}</field>'
            f'<value name="VALUE">{value}</value></block>')


def getp(ctype, inst, prop):
    return (f'<block type="component_set_get"><mutation component_type="{ctype}" set_or_get="get" '
            f'property_name="{prop}" is_generic="false" instance_name="{inst}"></mutation>'
            f'<field name="COMPONENT_SELECTOR">{inst}</field><field name="PROP">{prop}</field></block>')


def method(ctype, inst, meth, args=()):
    a = "".join(f'<value name="ARG{i}">{v}</value>' for i, v in enumerate(args))
    return (f'<block type="component_method"><mutation component_type="{ctype}" method_name="{meth}" '
            f'is_generic="false" instance_name="{inst}"></mutation>'
            f'<field name="COMPONENT_SELECTOR">{inst}</field>{a}</block>')


def gget(name):
    return f'<block type="lexical_variable_get"><field name="VAR">global {name}</field></block>'


def gset(name, value):
    return (f'<block type="lexical_variable_set"><field name="VAR">global {name}</field>'
            f'<value name="VALUE">{value}</value></block>')


def gdecl(name, value, x, y):
    return (f'<block type="global_declaration" x="{x}" y="{y}"><field name="NAME">{name}</field>'
            f'<value name="VALUE">{value}</value></block>')


def if_(cond, then, else_=None):
    m = '<mutation else="1"></mutation>' if else_ is not None else ""
    e = f'<statement name="ELSE">{nxt(else_)}</statement>' if else_ is not None else ""
    return (f'<block type="controls_if">{m}<value name="IF0">{cond}</value>'
            f'<statement name="DO0">{nxt(then)}</statement>{e}</block>')


def choose(cond, a, b):
    return (f'<block type="controls_choose"><value name="TEST">{cond}</value>'
            f'<value name="THENRETURN">{a}</value><value name="ELSERETURN">{b}</value></block>')


def compare(op, a, b):
    return (f'<block type="math_compare"><field name="OP">{op}</field>'
            f'<value name="A">{a}</value><value name="B">{b}</value></block>')


def minus(a, b):
    return f'<block type="math_subtract"><value name="A">{a}</value><value name="B">{b}</value></block>'


def join(*parts):
    v = "".join(f'<value name="ADD{i}">{p}</value>' for i, p in enumerate(parts))
    return f'<block type="text_join"><mutation items="{len(parts)}"></mutation>{v}</block>'


def negate(v):
    return f'<block type="logic_negate"><value name="BOOL">{v}</value></block>'


def trim(v):
    return f'<block type="text_trim"><value name="TEXT">{v}</value></block>'


def replace_all(src, seg, rep):
    return (f'<block type="text_replace_all"><value name="SEGMENT">{seg}</value>'
            f'<value name="TEXT">{src}</value><value name="REPLACEMENT">{rep}</value></block>')


def starts_with_d(v):
    # "contains" block, mode STARTS? App Inventor has text_starts_at -> index of piece (1 = starts with)
    return (f'<block type="text_starts_at"><value name="TEXT">{v}</value>'
            f'<value name="PIECE">{text("D")}</value></block>')


def color(hexrgb):
    return f'<block type="color_black"><field name="COLOR">#{hexrgb}</field></block>'


def send(v):
    return (f'<block type="procedures_callnoreturn"><mutation name="send"><arg name="c"></arg></mutation>'
            f'<field name="PROCNAME">send</field><value name="ARG0">{v}</value></block>')


CONNECTED = getp("BluetoothClient", "BluetoothClient1", "IsConnected")


def status_mode(t):
    return setp("Label", "lblMode", "Text", text("Mode: " + t))


def build_bky():
    B = [gdecl("cmd", text("S"), 20, 20), gdecl("held", boolean(False), 20, 70),
         gdecl("lights", boolean(False), 20, 120), gdecl("line", text(""), 20, 170)]

    body = if_(CONNECTED, [method("BluetoothClient", "BluetoothClient1", "SendText",
                                  ['<block type="lexical_variable_get"><field name="VAR">c</field></block>'])])
    B.append('<block type="procedures_defnoreturn" x="20" y="230"><mutation><arg name="c"></arg></mutation>'
             f'<field name="NAME">send</field><field name="VAR0">c</field>'
             f'<statement name="STACK">{body}</statement></block>')

    # connect / disconnect
    B.append(event("ListPicker", "lpConnect", "BeforePicking", [
        setp("ListPicker", "lpConnect", "Elements",
             getp("BluetoothClient", "BluetoothClient1", "AddressesAndNames"))], 20, 360))
    B.append(event("ListPicker", "lpConnect", "AfterPicking", [
        if_(method("BluetoothClient", "BluetoothClient1", "Connect",
                   [getp("ListPicker", "lpConnect", "Selection")]),
            [setp("Label", "lblStatus", "Text", text("● Connected - rover ready")),
             setp("Label", "lblStatus", "TextColor", color("00E676")),
             send(text("#"))],
            [setp("Label", "lblStatus", "Text", text("● Connection failed - try again")),
             setp("Label", "lblStatus", "TextColor", color("FF5252"))])], 20, 460))
    B.append(event("Button", "btnDisconnect", "Click", [
        send(text("D")),
        method("BluetoothClient", "BluetoothClient1", "Disconnect"),
        setp("Label", "lblStatus", "Text", text("● Not connected")),
        setp("Label", "lblStatus", "TextColor", color("FF5252")),
        setp("Label", "lblTele", "Text", text("Sonar -- cm"))], 20, 680))

    # held drive buttons
    y = 820
    for name, _t, c, _col in HOLD:
        B.append(event("Button", name, "TouchDown", [
            gset("cmd", text(c)), gset("held", boolean(True)), send(text(c))], 20, y))
        B.append(event("Button", name, "TouchUp", [
            gset("held", boolean(False)), gset("cmd", text("S")), send(text("S")), send(text("S"))], 420, y))
        y += 110
    B.append(event("Button", "btnStop", "Click", [
        gset("held", boolean(False)), gset("cmd", text("S")), send(text("S"))], 20, y))
    B.append(event("Button", "btnAllStop", "Click", [
        gset("held", boolean(False)), gset("cmd", text("S")), send(text("S")), send(text("D")),
        gset("lights", boolean(False)), setp("Button", "btnLights", "Text", text("LIGHTS: OFF")),
        status_mode("Manual (all stopped)")], 20, y + 90))

    # clock: repeat the held command + show the rover's "D<cm>" sonar line
    B.append(event("Clock", "Clock1", "Timer", [
        if_(gget("held"), [send(gget("cmd"))]),
        if_(CONNECTED, [
            if_(compare("GT", getp("BluetoothClient", "BluetoothClient1", "BytesAvailableToReceive"), num(0)),
                [gset("line", trim(method("BluetoothClient", "BluetoothClient1", "ReceiveText", [num(-1)]))),
                 if_(compare("EQ", starts_with_d(gget("line")), num(1)),
                     [setp("Label", "lblTele", "Text",
                           join(text("Sonar "), replace_all(gget("line"), text("D"), text("")),
                                text(" cm")))])])])], 820, 20))

    # speed slider 1..10 -> '0'..'9', MAX -> 'q'
    tp = ('<block type="lexical_variable_get"><mutation><eventparam name="thumbPosition"></eventparam>'
          '</mutation><field name="VAR">thumbPosition</field></block>')
    rounded = f'<block type="math_round"><field name="OP">ROUND</field><value name="NUM">{tp}</value></block>'
    B.append(event("Slider", "sldSpeed", "PositionChanged", [
        setp("Label", "lblSpeed", "Text", join(text("Speed: "), rounded)),
        send(minus(rounded, num(1)))], 820, 380))
    B.append(event("Button", "btnTurbo", "Click", [
        send(text("q")), setp("Label", "lblSpeed", "Text", text("Speed: MAX"))], 820, 560))

    # one-shot actions (mast, modes, calibrate)
    y = 660
    for name, _t, c, st in ONESHOT:
        body = [send(text(c))]
        if st:
            body.append(status_mode(st))
        B.append(event("Button", name, "Click", body, 820, y))
        y += 90

    # headlight toggle, horn (held)
    B.append(event("Button", "btnLights", "Click", [
        gset("lights", negate(gget("lights"))),
        send(choose(gget("lights"), text("W"), text("w"))),
        setp("Button", "btnLights", "Text", choose(gget("lights"), text("LIGHTS: ON"), text("LIGHTS: OFF")))],
        820, y))
    B.append(event("Button", "btnHorn", "TouchDown", [send(text("V"))], 820, y + 160))
    B.append(event("Button", "btnHorn", "TouchUp", [send(text("v"))], 820, y + 220))
    B.append(event("Form", "Screen1", "Initialize", [
        setp("Clock", "Clock1", "TimerEnabled", boolean(True))], 820, y + 300))

    return ('<xml xmlns="https://developers.google.com/blockly/xml">' + "".join(B) +
            '<yacodeblocks ya-version="208" language-version="33"></yacodeblocks></xml>')


PROPS = f"""#
#NAFSAN MARS R1 Controller
main=appinventor.ai_nafsan.{PROJ}.Screen1
name={PROJ}
assets=../assets
source=../src
build=../build
versioncode=1
versionname=1.0
useslocation=False
aname=NAFSAN MARS
sizing=Responsive
showlistsasjson=True
tutorialurl=
subsetjson=
actionbar=True
theme=AppTheme
color.primary=&HFFC1440E
color.primary.dark=&HFF8E2F08
color.accent=&HFF00B8D4
"""

# every command the firmware understands that the app should be able to send
FIRMWARE_CMDS = set("FBSGIHJLR") | set("0123456789") | set("qPOUuNKCWwVvAMD#")


def main():
    out = os.path.join(HERE, f"{PROJ}.aia")
    base = f"src/appinventor/ai_nafsan/{PROJ}/"
    scm, bky = build_scm(), build_bky()
    # sanity checks: valid JSON / XML, every block component exists on the screen, all commands covered
    xml.dom.minidom.parseString(bky)
    names = set()

    def walk(c):
        names.add(c["$Name"])
        for k in c.get("$Components", []):
            walk(k)
    walk(json.loads(scm.split("\n")[2])["Properties"])
    used = set(re.findall(r'instance_name="(\w+)"', bky))
    missing = used - names
    assert not missing, f"blocks use components that are not on the screen: {missing}"
    buttons = {n for n in names if n.startswith("btn")}
    no_handler = buttons - used
    assert not no_handler, f"buttons without blocks: {no_handler}"
    sent = set(re.findall(r'<field name="TEXT">(.)</field>', bky)) | set("0123456789")  # digits via slider
    lacking = FIRMWARE_CMDS - sent
    assert not lacking, f"firmware commands the app cannot send: {lacking}"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("youngandroidproject/project.properties", PROPS)
        z.writestr(base + "Screen1.scm", scm)
        z.writestr(base + "Screen1.bky", bky)
    print(f"wrote {out}  ({len(names)} components, {bky.count('component_event')} event blocks)")


if __name__ == "__main__":
    main()
