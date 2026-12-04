"""Build the Rev B drawing set for the Kresling actuation work: cover (G-0),
pump control schematic (E-1), hydraulic circuit (H-1), pump characterization (T-1). Usage: build_package.py ELEC.pdf HYD.pdf PUMP.png OUT_DIR"""
import base64
import os
import sys

from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter, Transformation

elec_pdf, hyd_pdf, pump_png, out_dir = sys.argv[1:5]
os.makedirs(out_dir, exist_ok=True)
A3 = (1190.52, 841.896)

CSS = """
@page { size: 420mm 297mm; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font-family: Inter, Helvetica, Arial, sans-serif; color: #1d232a; }
.sheet { width: 420mm; height: 297mm; padding: 9mm; position: relative; page-break-after: always; }
.frame { border: 0.6mm solid #222; height: 100%; padding: 12mm 14mm; position: relative; }
h1 { font-size: 30pt; margin: 0 0 2mm; font-weight: 700; letter-spacing: -0.2pt; }
h2 { font-size: 13pt; margin: 0 0 3mm; font-weight: 700; color: #1F3B57; text-transform: none; }
.sub { font-size: 13pt; color: #4a5560; margin-bottom: 9mm; }
table { border-collapse: collapse; width: 100%; font-size: 9.5pt; }
th { text-align: left; background: #1F3B57; color: #fff; font-weight: 600; padding: 1.6mm 2.2mm; }
td { padding: 1.5mm 2.2mm; border-bottom: 0.25mm solid #d9dee3; vertical-align: top; }
tr:nth-child(even) td { background: #f5f7f9; }
.grid { display: grid; grid-template-columns: 1fr 1.55fr; gap: 10mm; }
.box { margin-bottom: 7mm; }
.note { font-size: 9.5pt; line-height: 1.5; margin: 0; padding-left: 4.5mm; }
.tag { font-weight: 600; white-space: nowrap; }
.tb { position: absolute; right: 9mm; bottom: 9mm; width: 132mm; border: 0.4mm solid #222; font-size: 9pt; background: #fff; }
.tb div { display: grid; grid-template-columns: 22mm 1fr; border-top: 0.25mm solid #222; }
.tb div:first-child { border-top: none; }
.tb span { padding: 1.6mm 2mm; }
.tb span:first-child { color: #666; border-right: 0.25mm solid #222; }
.status { display: inline-block; padding: 0.4mm 2mm; border-radius: 1mm; font-size: 8.5pt; font-weight: 600; }
.built { background: #DFF0E3; color: #1E6B34; }
.planned { background: #FFF1D6; color: #8A5A00; }
.fig { width: 100%; max-height: 190mm; object-fit: contain; display: block; margin: 0 auto; }
.kv { font-size: 10pt; line-height: 1.6; }
.kv b { color: #1F3B57; }
"""


def title_block(dwg, title):
    return """<div class="tb">
<div><span>Title</span><span><b>%s</b></span></div>
<div><span>Project</span><span>Kresling Actuation, CEE 345, Princeton University</span></div>
<div><span>Team</span><span>Mark, Sean, Josh</span></div>
<div><span>Drawing</span><span>%s &nbsp;&nbsp; Rev B &nbsp;&nbsp; 2026-12-03 &nbsp;&nbsp; Size A3</span></div>
</div>""" % (title, dwg)


equipment = [
    ("U1", "Controller", "Arduino Mega 2560, USB to laptop", "n/a"),
    ("P-1", "Pump", "Alphacool VPP Apex, 12 V, 14 W, 4-pin PWM + tach", "D11 PWM (25 kHz) via R1 1k; D3 tach via R2 1k"),
    ("R1, R2", "Series resistors", "1k, protect D11 and D3 if the signal wires are swapped", "In the PWM and tach lines"),
    ("R3", "Pull-up", "10k, open-collector tach to 5 V", "D3 to 5V"),
    ("J1", "12 V supply", "Isolated wall adapter, screw terminal, SATA lead to the pump", "Adapter negative tied to Arduino GND"),
    ("TK-1", "Reservoir", "Water reservoir feeding the pump", "n/a"),
    ("Cells", "Kresling array", "Water-actuated Kresling cell(s)", "n/a"),
]
rows = "".join('<tr><td class="tag">%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % e for e in equipment)

cover = """<div class="sheet"><div class="frame">
<h1>Kresling Actuation</h1>
<div class="sub">Drawing set, Rev B &nbsp;&middot;&nbsp; CEE 345 Final Project, Princeton University &nbsp;&middot;&nbsp; Mark, Sean, Josh &nbsp;&middot;&nbsp; 2026-12-03</div>
<div class="grid">
 <div>
  <div class="box"><h2>Sheet index</h2>
   <table><tr><th>Sheet</th><th>Drawing</th><th>Title</th><th>Source</th></tr>
   <tr><td>1</td><td class="tag">G-0</td><td>Cover, equipment list, notes</td><td>n/a</td></tr>
   <tr><td>2</td><td class="tag">E-1</td><td>Pump control schematic</td><td>KiCad (.kicad_sch)</td></tr>
   <tr><td>3</td><td class="tag">H-1</td><td>Hydraulic circuit</td><td>draw.io (.drawio)</td></tr>
   <tr><td>4</td><td class="tag">T-1</td><td>Pump characterization (measured)</td><td>pump_curve.py</td></tr>
   </table></div>
  <div class="box"><h2>What this covers</h2>
   <p class="note" style="padding-left:0">The Kresling cells are actuated with water pressure from a PWM-controlled
   pump. An Arduino Mega sets the pump speed over its 4-pin PWM wire and reads the speed back from the tach wire.
   Sweeping the PWM duty maps each setting to a pump speed, which is the starting point for matching the pump to
   the cells.</p></div>
  <div class="box"><h2>General notes</h2>
   <ol class="note">
    <li>All grounds are common: adapter negative, pump SATA ground, Arduino GND.</li>
    <li>Nothing from the 12 V side connects to the Arduino 5V pin.</li>
    <li>Wire with USB and the adapter unplugged. Fill the loop before running the pump.</li>
    <li>The pump runs at full speed while the Arduino resets (nothing drives the PWM wire).</li>
   </ol></div>
  <div class="box"><h2>Revisions</h2>
   <table><tr><th>Rev</th><th>Date</th><th>Description</th></tr>
   <tr><td>A</td><td>2026-12-03</td><td>Full thermal testbed concept.</td></tr>
   <tr><td>B</td><td>2026-12-03</td><td>Reduced to the Kresling actuation hardware in use.</td></tr></table></div>
 </div>
 <div>
  <div class="box"><h2>Equipment and connections</h2>
   <table><tr><th>Tag</th><th>Item</th><th>Part or rating</th><th>Connection</th></tr>%s</table></div>
  <div class="box"><h2>Open items</h2>
   <ol class="note">
    <li>Number of Kresling cells and how they are plumbed.</li>
    <li>Pressure and flow measurement, to turn the duty-to-RPM curve into head and flow.</li>
    <li>Why the pump tops out near 3985 RPM, below its 4500 RPM rating (check the adapter voltage at 100%% duty).</li>
   </ol></div>
 </div>
</div>
%s
</div></div>""" % (rows, title_block("G-0", "Cover, equipment list, notes"))

img = base64.b64encode(open(pump_png, "rb").read()).decode()
pump = """<div class="sheet"><div class="frame">
<h1 style="font-size:22pt">Pump characterization: PWM duty to speed</h1>
<div class="sub" style="margin-bottom:5mm">Alphacool VPP Apex in the loop, measured 2026-12-03 with 0 to 100%% duty sweeps, 5 s per step. Shown: the 6:35 PM sweep.</div>
<div style="display:grid; grid-template-columns: 2.1fr 1fr; gap: 9mm;">
 <img class="fig" src="data:image/png;base64,%s">
 <div class="kv">
  <h2>Result</h2>
  <b>Idle at 0%%:</b> 2209 RPM. The pump never stops on PWM alone.<br>
  <b>10 to 70%%:</b> linear, RPM = 23.2 &times; duty + 2265 (worst point within 5 RPM).<br>
  <b>80%% and up:</b> flat at about 3985 RPM, below the 4500 RPM rating.<br>
  <b>Repeatability:</b> a second sweep 12 minutes earlier matched every step within 7 RPM.<br>
  <b>Start-up spike:</b> the pump runs at full speed for about 2 s while the Arduino resets; those readings are excluded.<br><br>
  <h2>Using it</h2>
  For a target speed in the linear range:<br>duty = (RPM &minus; 2265) / 23.2.<br>
  Example: 3000 RPM needs about 32%% duty.<br><br>
  <h2>Next</h2>
  Repeat the sweep with the pressure and flow sensors installed to get head and flow at each duty, the curve the
  cell geometry has to match. Check the adapter voltage at 100%% duty to see whether supply sag explains the
  3985 RPM ceiling.
 </div>
</div>
%s
</div></div>""" % (img, title_block("T-1", "Pump characterization (measured)"))

html = "<html><head><meta charset='utf-8'><style>%s</style></head><body>%s%s</body></html>" % (CSS, cover, pump)
cover_pdf = os.path.join(out_dir, "_cover.pdf")
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    pg.set_content(html, wait_until="networkidle")
    pg.pdf(path=cover_pdf, width="420mm", height="297mm", print_background=True)
    b.close()

w = PdfWriter()
cov = PdfReader(cover_pdf)
w.add_page(cov.pages[0])
for src in (elec_pdf, hyd_pdf):
    hp = PdfReader(src).pages[0]
    k = min(A3[0] / float(hp.mediabox.width), A3[1] / float(hp.mediabox.height))
    if abs(k - 1) > 0.01:
        hp.add_transformation(Transformation().scale(k, k))
        hp.mediabox.lower_left = (0, 0)
        hp.mediabox.upper_right = (A3[0], A3[1])
        hp.cropbox.lower_left = (0, 0)
        hp.cropbox.upper_right = (A3[0], A3[1])
    w.add_page(hp)
w.add_page(cov.pages[1])
w.add_metadata({"/Title": "Kresling Actuation: Drawing Set Rev B", "/Author": "Mark, Sean, Josh"})
out = os.path.join(out_dir, "Kresling_Actuation_Drawing_Set_RevB.pdf")
with open(out, "wb") as f:
    w.write(f)
os.remove(cover_pdf)
print("wrote", out)
