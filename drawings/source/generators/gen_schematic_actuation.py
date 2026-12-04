"""Generate the KiCad 7 schematic for the CEE345 Kresling thermal testbed.

Writes a KiCad project folder with the schematic, a project symbol library
(Arduino Mega and the sensor modules), and a sym-lib-table.
"""
import math
import os
import re
import sys
import uuid

LIB_DIR = "/usr/share/kicad/symbols/"
PROJECT = "kresling_actuation_electrical"
OUT = sys.argv[1] if len(sys.argv) > 1 else PROJECT
ROOT_UUID = "6f1d3e0a-5c2b-4c3e-9a51-2b7d8a1c0001"
F = '(effects (font (size 1.27 1.27))'


def uid():
    return str(uuid.uuid4())


def r2(v):
    return round(v, 4)


# ------------------------------------------------------------ custom symbols

def pin(etype, x, y, ang, name, num, length=2.54):
    return ('(pin %s line (at %s %s %d) (length %s) (name "%s" %s)) (number "%s" %s)))'
            % (etype, r2(x), r2(y), ang, length, name, F, num, F))


def custom_symbol(name, ref, value, body, pins, texts=(), pin_numbers_hide=True, ref_at=None, val_at=None):
    (x1, y1), (x2, y2) = body
    ref_at = ref_at or (x1, y1 + 1.27)
    val_at = val_at or (x1, y2 - 1.27)
    s = ['(symbol "%s" %s(in_bom yes) (on_board yes)' % (name, "(pin_numbers hide) " if pin_numbers_hide else "")]
    s.append('(property "Reference" "%s" (at %s %s 0) %s (justify left)))' % (ref, ref_at[0], ref_at[1], F))
    s.append('(property "Value" "%s" (at %s %s 0) %s (justify left)))' % (value, val_at[0], val_at[1], F))
    s.append('(property "Footprint" "" (at 0 0 0) %s hide))' % F)
    s.append('(property "Datasheet" "" (at 0 0 0) %s hide))' % F)
    s.append('(symbol "%s_0_1" (rectangle (start %s %s) (end %s %s) (stroke (width 0.254) (type default)) (fill (type background)))'
             % (name, x1, y1, x2, y2))
    for t, x, y in texts:
        s.append('(text "%s" (at %s %s 0) %s))' % (t, x, y, F))
    s.append(')')
    s.append('(symbol "%s_1_1" %s)' % (name, " ".join(pins)))
    s.append(')')
    return "\n".join(s)


CUSTOM = {}
# Arduino Mega 2560: only the pins this testbed uses.
mega_pins = []
for i in range(11):
    mega_pins.append(pin("input", -12.7, 12.7 - 2.54 * i, 0, "A%d" % i, "A%d" % i))
for y, name, et in [(12.7, "D2/INT4", "input"), (10.16, "D3/INT5", "input"), (5.08, "D10/PWM", "output"),
                    (2.54, "D11/OC1A", "output"), (-2.54, "D20/SDA", "bidirectional"), (-5.08, "D21/SCL", "output")]:
    mega_pins.append(pin(et, 12.7, y, 180, name, name.split("/")[0]))
mega_pins.append(pin("power_out", 0, 21.59, 270, "5V", "5V"))
mega_pins.append(pin("power_in", 0, -25.4, 90, "GND", "GND"))
CUSTOM["Arduino_Mega2560_Full"] = custom_symbol(
    "Arduino_Mega2560", "U", "Arduino_Mega2560", ((-10.16, 19.05), (10.16, -22.86)), mega_pins,
    texts=[("USB-B to laptop", 0, -15.24)], ref_at=(-10.16, 22.86), val_at=(1.27, 22.86))
CUSTOM.pop("Arduino_Mega2560_Full")
CUSTOM["Arduino_Mega2560"] = custom_symbol(
    "Arduino_Mega2560", "U", "Arduino_Mega2560", ((-10.16, 7.62), (10.16, -7.62)),
    [pin("input", 12.7, 2.54, 180, "D3/INT5", "D3"), pin("output", 12.7, -2.54, 180, "D11/OC1A", "D11"),
     pin("power_out", 0, 10.16, 270, "5V", "5V"), pin("power_in", 0, -10.16, 90, "GND", "GND")],
    texts=[("USB", -6.35, 0)], ref_at=(-10.16, 11.43), val_at=(1.27, 11.43))


def module(name, value, pinlist):
    n = len(pinlist)
    top = 1.27 * (n - 1)
    ps = [pin(et, -7.62, top - 2.54 * i, 0, nm, str(i + 1)) for i, (nm, et) in enumerate(pinlist)]
    h = top + 2.54
    return custom_symbol(name, "U", value, ((-5.08, h), (10.16, -h)), ps,
                         pin_numbers_hide=False, ref_at=(-5.08, h + 1.27), val_at=(-5.08, -h - 1.27))


_unused = module("Pressure_Sensor", "SEN0257",
                                   [("VCC", "power_in"), ("OUT", "output"), ("GND", "power_in")])
_unused = module("Flow_Sensor", "Flow sensor",
                               [("VCC", "power_in"), ("PULSE", "output"), ("GND", "power_in")])
_unused = module("I2C_Module", "I2C module",
                              [("VCC", "power_in"), ("SDA", "bidirectional"), ("SCL", "input"), ("GND", "power_in")])


# ------------------------------------------------------------ library access

def block(text, name):
    i = text.find('(symbol "%s"' % name)
    if i < 0:
        raise KeyError(name)
    d = 0
    for j in range(i, len(text)):
        if text[j] == '(':
            d += 1
        elif text[j] == ')':
            d -= 1
            if d == 0:
                return text[i:j + 1]


_cache = {}


def lib_symbol(lib_id):
    if lib_id in _cache:
        return _cache[lib_id]
    lib, name = lib_id.split(":")
    if lib == "testbed":
        b = CUSTOM[name]
    else:
        b = block(open(LIB_DIR + lib + ".kicad_sym").read(), name)
    pins = {}
    for m in re.finditer(r'\(pin (\w+) \w+ \(at ([-\d.]+) ([-\d.]+) (\d+)\) \(length ([\d.]+)\).*?\(number "([^"]*)"', b, re.S):
        pins[m.group(6)] = (float(m.group(2)), float(m.group(3)), int(m.group(4)))
    emb = b.replace('(symbol "%s"' % name, '(symbol "%s"' % lib_id, 1)
    _cache[lib_id] = (emb, pins)
    return _cache[lib_id]


# ------------------------------------------------------------ schematic model

items = []
used = []
pwr_n = [0]
placed = {}


def place(lib_id, ref, value, x, y, rot=0, ref_off=(2.54, -1.27), val_off=(2.54, 1.27),
          ref_just="left", val_just="left", hide_ref=False, hide_val=False):
    emb, pins = lib_symbol(lib_id)
    if lib_id not in used:
        used.append(lib_id)
    placed[ref] = (lib_id, x, y, rot)
    pin_s = " ".join('(pin "%s" (uuid %s))' % (p, uid()) for p in pins)
    rh = " hide" if hide_ref else ""
    rj = " (justify %s)" % ref_just if ref_just else ""
    vj = " (justify %s)" % val_just if val_just else ""
    vh = " hide" if hide_val else ""
    items.append(
        '(symbol (lib_id "%s") (at %s %s %d) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid %s)\n'
        '  (property "Reference" "%s" (at %s %s %d) (effects (font (size 1.27 1.27))%s%s))\n'
        '  (property "Value" "%s" (at %s %s %d) (effects (font (size 1.27 1.27))%s%s))\n'
        '  (property "Footprint" "" (at %s %s 0) %s hide))\n'
        '  (property "Datasheet" "~" (at %s %s 0) %s hide))\n'
        '  %s\n'
        '  (instances (project "%s" (path "/%s" (reference "%s") (unit 1))))\n)'
        % (lib_id, r2(x), r2(y), rot, uid(), ref, r2(x + ref_off[0]), r2(y + ref_off[1]), rot % 180, rj, rh,
           value, r2(x + val_off[0]), r2(y + val_off[1]), rot % 180, vj, vh, x, y, F, x, y, F, pin_s,
           PROJECT, ROOT_UUID, ref))


def pin_xy(ref, num):
    lib_id, X, Y, rot = placed[ref]
    px, py, ang = lib_symbol(lib_id)[1][num]
    a = math.radians(rot)
    rx = px * math.cos(a) - py * math.sin(a)
    ry = px * math.sin(a) + py * math.cos(a)
    outward = (ang + rot + 180) % 360        # lib angle convention, y up
    return r2(X + rx), r2(Y - ry), outward


def wire(x1, y1, x2, y2):
    items.append('(wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid %s))'
                 % (r2(x1), r2(y1), r2(x2), r2(y2), uid()))


def junction(x, y):
    items.append('(junction (at %s %s) (diameter 0) (color 0 0 0 0) (uuid %s))' % (r2(x), r2(y), uid()))


def label(name, x, y, ang):
    just = {0: "left bottom", 90: "left bottom", 180: "right bottom", 270: "right bottom"}[ang]
    items.append('(label "%s" (at %s %s %d) (fields_autoplaced) (effects (font (size 1.27 1.27)) (justify %s)) (uuid %s))'
                 % (name, r2(x), r2(y), ang, just, uid()))


def power(net, x, y, rot=0):
    pwr_n[0] += 1
    place("power:" + net, "#PWR%02d" % pwr_n[0], net, x, y, rot,
          ref_off=(0, 6.35), val_off=(0, -3.81 if net != "GND" else 5.08), ref_just="", val_just="",
          hide_ref=True)


DIRS = {0: (1, 0), 90: (0, -1), 180: (-1, 0), 270: (0, 1)}   # lib angle -> screen step


def connect(ref, num, net, stub=5.08):
    """Short wire out of a pin, ending in a label or a power symbol."""
    x, y, out = pin_xy(ref, num)
    dx, dy = DIRS[out]
    if net in ("+5V", "+12V", "GND"):
        want = 270 if net == "GND" else 90           # down for ground, up for supplies
        if out == want:
            ex, ey = x + dx * stub / 2, y + dy * stub / 2
            wire(x, y, ex, ey)
        else:
            mx, my = x + dx * 2.54, y + dy * 2.54
            wire(x, y, mx, my)
            vx, vy = DIRS[want]
            ex, ey = mx + vx * 2.54, my + vy * 2.54
            wire(mx, my, ex, ey)
        power(net, ex, ey)
    else:
        ex, ey = x + dx * stub, y + dy * stub
        wire(x, y, ex, ey)
        label(net, ex, ey, out)


def text(s, x, y, size=1.27, bold=False):
    s = s.replace('"', "'")
    items.append('(text "%s" (at %s %s 0) (effects (font (size %s %s)%s) (justify left bottom)) (uuid %s))'
                 % (s, r2(x), r2(y), size, size, " bold" if bold else "", uid()))


def frame(x1, y1, x2, y2, title):
    items.append('(rectangle (start %s %s) (end %s %s) (stroke (width 0.254) (type dash) (color 0 0 0 0)) (fill (type none)) (uuid %s))'
                 % (x1, y1, x2, y2, uid()))
    text(title, x1 + 2.54, y1 + 5.08, 1.778, bold=True)



def global_label(name, x, y, ang, shape):
    just = "left" if ang == 0 else "right"
    items.append('(global_label "%s" (shape %s) (at %s %s %d) (fields_autoplaced) (effects (font (size 1.27 1.27)) (justify %s)) (uuid %s) '
                 '(property "Intersheetrefs" "${INTERSHEET_REFS}" (at %s %s 0) (effects (font (size 1.27 1.27)) hide)))'
                 % (name, shape, r2(x), r2(y), ang, just, uid(), r2(x), r2(y)))


D = -27.94   # vertical shift so the drawing sits higher on the page
frame(25.4, 63.5 + D, 180.34, 134.62 + D, "Arduino Mega 2560: pump speed control and tach readback")
place("testbed:Arduino_Mega2560", "U1", "Arduino Mega 2560", 76.2, 101.6 + D, ref_off=(-10.16, -11.43),
      val_off=(1.27, -11.43))
connect("U1", "5V", "+5V")
connect("U1", "GND", "GND")
place("Device:R", "R2", "1k", 132.08, 99.06 + D, rot=90, ref_off=(-1.91, -1.9), val_off=(1.91, -1.9), ref_just="", val_just="")
place("Device:R", "R3", "10k", 104.14, 87.63 + D, ref_off=(-2.54, 0), val_off=(1.27, 0), ref_just="right", val_just="left")
place("Device:R", "R1", "1k", 132.08, 104.14 + D, rot=90, ref_off=(-1.91, -1.9), val_off=(1.91, -1.9), ref_just="", val_just="")
x, y, _ = pin_xy("U1", "D3"); rx, ry, _ = pin_xy("R2", "1"); jx, jy, _ = pin_xy("R3", "2")
wire(x, y, jx, y); wire(jx, y, rx, ry); wire(jx, jy, jx, y); junction(jx, y)
connect("R3", "1", "+5V")
x, y, _ = pin_xy("U1", "D11"); rx, ry, _ = pin_xy("R1", "1"); wire(x, y, rx, ry)
x, y, _ = pin_xy("R2", "2"); wire(x, y, 165.1, y); global_label("PUMP_TACH", 165.1, y, 0, "input")
x, y, _ = pin_xy("R1", "2"); wire(x, y, 165.1, y); global_label("PUMP_PWM", 165.1, y, 0, "output")
text("USB-B to laptop: power and serial logging.", 30.48, 121.92 + D)
text("Arduino GND is tied to the 12 V adapter's negative terminal (the pump's SATA ground).", 30.48, 125.73 + D)
text("Nothing from the 12 V side connects to the 5V pin.", 30.48, 129.54 + D)

frame(198.12, 81.28 + D, 271.78, 124.46 + D, "To the pump (not modeled)")
for k, line in enumerate(["Feeds into the Alphacool VPP Apex", "pump's 4-pin cable:",
                          "  PUMP_TACH  <- tach wire (open collector)", "  PUMP_PWM   -> PWM wire (25 kHz)", "",
                          "Pump power: SATA plug from the", "12 V wall adapter (yellow +12 V, black GND)."]):
    if line:
        text(line, 203.2, 95.25 + D + 3.81 * k)

frame(25.4, 142.24 + D, 271.78, 175.26 + D, "Notes")
for k, line in enumerate([
        "1. R1 and R2 (1k) limit current to a few mA if the PWM and tach wires are swapped by mistake.",
        "2. R3 (10k) pulls the open-collector tach line up to 5 V. The pump gives 2 pulses per revolution.",
        "3. D11 is Timer1 output A, set to 25 kHz in vpp_pump_test.ino. D3 is interrupt INT5 for the tach.",
        "4. Measured 2026-12-03 (two sweeps): 2209 RPM at 0 %, RPM = 23.2 x duty + 2265 from 10 to 70 %, about 3985 RPM max.",
        "5. Labels with the same name are connected (PUMP_PWM, PUMP_TACH)."]):
    text(line, 30.48, 152.4 + D + 4.445 * k)

# ------------------------------------------------------------ write files

def write():
    os.makedirs(OUT, exist_ok=True)
    libsyms = "\n".join(lib_symbol(l)[0] for l in used)
    sch = ('(kicad_sch (version 20230121) (generator eeschema)\n(uuid %s)\n(paper "A4")\n'
           '(title_block (title "Kresling Actuation: Pump Control Schematic") (date "2026-12-03") (rev "B")\n'
           '  (company "Princeton University, CEE 345 Final Project")\n'
           '  (comment 1 "PWM speed control and tach readback, Alphacool VPP Apex pump")\n'
           '  (comment 2 "Team: Mark, Sean, Josh"))\n'
           '(lib_symbols\n%s\n)\n%s\n(sheet_instances (path "/" (page "1")))\n)\n'
           % (ROOT_UUID, libsyms, "\n".join(items)))
    open(os.path.join(OUT, PROJECT + ".kicad_sch"), "w").write(sch)
    lib = '(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)\n%s\n)\n' % "\n".join(CUSTOM.values())
    open(os.path.join(OUT, "testbed.kicad_sym"), "w").write(lib)
    open(os.path.join(OUT, "sym-lib-table"), "w").write(
        '(sym_lib_table\n  (lib (name "testbed")(type "KiCad")(uri "${KIPRJMOD}/testbed.kicad_sym")(options "")(descr "CEE345 testbed modules"))\n)\n')
    open(os.path.join(OUT, PROJECT + ".kicad_pro"), "w").write(
        '{\n  "meta": {\n    "filename": "%s.kicad_pro",\n    "version": 1\n  },\n  "sheets": [["%s", ""]]\n}\n'
        % (PROJECT, ROOT_UUID))
    print("wrote", OUT)


write()
