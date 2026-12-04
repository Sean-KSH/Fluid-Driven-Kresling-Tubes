"""Hydraulic diagram for the Kresling actuation loop, as a draw.io file."""
import sys
from xml.sax.saxutils import escape

OUT = sys.argv[1] if len(sys.argv) > 1 else "kresling_actuation_hydraulic.drawio"
W, H = 1587, 1123          # A3 landscape at 96 px per inch
LINE = "#1F3B57"           # process line
SIG = "#C0392B"            # signal line
cells = []
n = [0]


def nid():
    n[0] += 1
    return "c%d" % n[0]


def vertex(x, y, w, h, style, value=""):
    i = nid()
    cells.append('<mxCell id="%s" value="%s" style="%s" vertex="1" parent="1">'
                 '<mxGeometry x="%s" y="%s" width="%s" height="%s" as="geometry"/></mxCell>'
                 % (i, escape(value, {'"': "&quot;"}), style, x, y, w, h))
    return i


def text(x, y, w, h, value, size=12, bold=False, align="left", valign="middle", color="#222222"):
    st = ("text;html=1;whiteSpace=wrap;fontFamily=Helvetica;fontSize=%d;align=%s;verticalAlign=%s;fontColor=%s;%s"
          % (size, align, valign, color, "fontStyle=1;" if bold else ""))
    return vertex(x, y, w, h, st, value)


def line(pts, color=LINE, width=2.5, dash=None, arrow=False):
    i = nid()
    st = "endArrow=%s;endFill=1;endSize=10;html=1;rounded=0;strokeColor=%s;strokeWidth=%s;%s" % (
        "block" if arrow else "none", color, width, ("dashed=1;dashPattern=%s;" % dash) if dash else "")
    mids = "".join('<mxPoint x="%s" y="%s"/>' % p for p in pts[1:-1])
    cells.append('<mxCell id="%s" style="%s" edge="1" parent="1"><mxGeometry relative="1" as="geometry">'
                 '<mxPoint x="%s" y="%s" as="sourcePoint"/><mxPoint x="%s" y="%s" as="targetPoint"/>'
                 '%s</mxGeometry></mxCell>'
                 % (i, st, pts[0][0], pts[0][1], pts[-1][0], pts[-1][1],
                    ('<Array as="points">%s</Array>' % mids) if mids else ""))


def bubble(cx, cy, tag, r=24):
    vertex(cx - r, cy - r, 2 * r, 2 * r,
           "shape=mxgraph.pid2inst.discInst;mounting=field;html=1;whiteSpace=wrap;fontSize=12;fontStyle=1;"
           "fillColor=#FFFFFF;strokeColor=#222222;strokeWidth=1.5;", tag)



# ---------------------------------------------------------------- frame and title
vertex(20, 20, W - 40, H - 40, "rounded=0;html=1;fillColor=none;strokeColor=#222222;strokeWidth=2;")
text(45, 32, 900, 34, "Kresling Actuation: Hydraulic Circuit", 22, True)
text(45, 66, 1200, 22, "The pump drives water from the reservoir into the Kresling cells to actuate them; "
     "water returns to the reservoir. Pump speed is set by the Arduino (sheet E-1).", 13, color="#444444")

# reservoir
vertex(182, 432, 216, 196, "rounded=0;html=1;fillColor=#DCEBF7;strokeColor=none;")
vertex(180, 390, 220, 260, "shape=mxgraph.pid.vessels.tank;html=1;fillColor=none;strokeColor=#222222;strokeWidth=2;")
text(180, 470, 220, 50, "<b>TK-1</b><br>Water reservoir", 14, align="center")

# pump
line([(400, 620), (520, 620)], arrow=True)
vertex(520, 572, 96, 96, "shape=mxgraph.pid.pumps.centrifugal_pump_1;html=1;fillColor=#FFFFFF;strokeColor=#222222;strokeWidth=2;")
text(630, 640, 230, 50, "<b>P-1</b> Alphacool VPP Apex<br>12 V, 4-pin PWM + tach", 13)
line([(611, 582), (660, 582), (660, 470), (800, 470)], arrow=True)

# Kresling cells
vertex(800, 330, 400, 280, "rounded=0;html=1;fillColor=#FCFAF7;strokeColor=#A0522D;strokeWidth=1.5;dashed=1;dashPattern=8 4;")
text(815, 338, 360, 22, "<b>Kresling array</b> (actuated by water pressure)", 13, color="#7A3E12")
vertex(930, 380, 140, 180, "shape=hexagon;perimeter=hexagonPerimeter2;html=1;size=0.25;fillColor=#FCE9D9;"
       "strokeColor=#A0522D;strokeWidth=2;fontSize=14;fontStyle=1;whiteSpace=wrap;", "Kresling<br>cell(s)")
line([(800, 470), (930, 470)])
line([(1070, 470), (1200, 470)])
text(815, 572, 370, 34, "Number of cells and how they are plumbed are still being decided.", 11,
     align="center", color="#444444")

# return
line([(1200, 470), (1320, 470), (1320, 230), (290, 230), (290, 387)], arrow=True)
text(640, 206, 300, 20, "Return line to reservoir", 12, align="center", color="#444444")

# controller
vertex(470, 800, 300, 74, "rounded=1;arcSize=10;html=1;fillColor=#EEF3F8;strokeColor=#1F3B57;strokeWidth=1.5;"
       "whiteSpace=wrap;fontSize=13;", "<b>Arduino Mega 2560</b><br>pump speed control (sheet E-1)")
line([(568, 800), (568, 668)], color=SIG, width=1.5, dash="4 3")
text(576, 720, 160, 40, "PWM out (D11)<br>tach in (D3)", 11, color=SIG)

# legend
vertex(860, 800, 360, 110, "rounded=0;html=1;fillColor=#FFFFFF;strokeColor=#999999;")
text(874, 806, 200, 20, "Legend", 13, True)
line([(880, 845), (950, 845)], color=LINE, width=2.5)
text(962, 835, 250, 20, "Water line (silicone tubing)", 11)
line([(880, 875), (950, 875)], color=SIG, width=1.5, dash="4 3")
text(962, 865, 250, 20, "Electrical signal", 11)

# title block
tb_x, tb_y, tb_w = 1050, 930, 500
vertex(tb_x, tb_y, tb_w, 150, "rounded=0;html=1;fillColor=#FFFFFF;strokeColor=#222222;strokeWidth=1.5;")
rows = [("Title", "Kresling Actuation: Hydraulic Circuit"),
        ("Project", "Princeton University, CEE 345 Final Project"),
        ("Team", "Mark, Sean, Josh"),
        ("Drawing", "H-1      Rev B      2026-12-03      Size A3")]
for k, (a, b) in enumerate(rows):
    y = tb_y + 37.5 * k
    if k:
        line([(tb_x, y), (tb_x + tb_w, y)], color="#222222", width=1)
    text(tb_x + 8, y + 2, 70, 34, a, 10, color="#666666")
    text(tb_x + 80, y + 2, tb_w - 88, 34, b, 13 if k == 0 else 12, bold=(k == 0))
line([(tb_x + 75, tb_y), (tb_x + 75, tb_y + 150)], color="#222222", width=1)

xml = ('<mxfile host="drawio"><diagram name="H-1 Hydraulic circuit" id="h1">'
       '<mxGraphModel dx="1600" dy="1100" grid="1" gridSize="10" guides="1" page="1" pageScale="1" '
       'pageWidth="%d" pageHeight="%d" background="#FFFFFF" math="0" shadow="0"><root><mxCell id="0"/>'
       '<mxCell id="1" parent="0"/>%s</root></mxGraphModel></diagram></mxfile>' % (W, H, "".join(cells)))
open(OUT, "w").write(xml)
print("wrote", OUT)
