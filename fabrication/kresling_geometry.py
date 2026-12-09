"""Read the laser-cut Kresling pattern and compute its folded geometry.

Reads the line segments from the Silhouette Studio file (.studio3), draws the
pattern as an SVG (cut, mountain, valley), and solves the rigid-panel Kresling equations
for the two compatible stage heights.

    python fabrication/kresling_geometry.py
    python fabrication/kresling_geometry.py path/to/pattern.studio3 --out some/folder

The .studio3 format is not documented. This script relies on what we found in
our file: each shape is stored as a "Polygon" record, and each vertex is the
bytes 01 11 00 00 00 followed by x and y as little-endian float32 in mm.
Shapes 0 to 2 are cut lines (tower outline and two end caps), shape 3 is the
long diagonals (valley folds), and shape 4 is the short diagonals and polygon
edges (mountain folds).
"""

import argparse
import math
import re
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_FILE = HERE / "Kresling_Array_Option_3_ABAB.studio3"
DEFAULT_OUT = HERE

CUT, VALLEY, MOUNTAIN = "cut", "valley", "mountain"
ROLE_BY_INDEX = {0: CUT, 1: CUT, 2: CUT, 3: VALLEY, 4: MOUNTAIN}
COLORS = {CUT: "#2ca02c", MOUNTAIN: "#d62728", VALLEY: "#1f3fd6"}


def read_shapes(path):
    """Return a list of vertex lists, one per Polygon record in the file."""
    data = Path(path).read_bytes()
    starts = [m.start() for m in re.finditer(rb"Polygon\x00", data)] + [len(data)]
    shapes = []
    for a, b in zip(starts, starts[1:]):
        pts = []
        for m in re.finditer(rb"\x01\x11\x00\x00\x00(.{8})", data[a:b], re.S):
            x, y = struct.unpack("<ff", m.group(1))
            pts.append((x, y))
        shapes.append(pts)
    return shapes


def segments(pts):
    """Vertices are stored as start/end pairs."""
    return [(pts[i], pts[i + 1]) for i in range(0, len(pts) - 1, 2)]


def measure(shapes):
    """Pull a, stage height, and offset out of the fold lines."""
    valley = segments(shapes[3])
    mountain = segments(shapes[4])
    # Polygon edges are drawn as long horizontal runs, so measure from the diagonals.
    short = [s for s in mountain if abs(s[0][1] - s[1][1]) > 1e-3]
    offset = abs(short[0][0][0] - short[0][1][0])
    stage_h = abs(short[0][0][1] - short[0][1][1])
    dx_long = abs(valley[0][0][0] - valley[0][1][0])
    a = dx_long - offset
    rows = {round(p[1], 1) for seg in valley for p in seg}
    return a, stage_h, offset, len(rows) - 1


def kresling_states(a, H, s, n):
    """Rigid-panel heights and twists that fit the flat-pattern panel.

    A bottom vertex joins two neighboring top vertices by the diagonals
    b (short) and c (long):
        b^2 = h^2 + 2R^2 (1 - cos t)
        c^2 = h^2 + 2R^2 (1 - cos(t + 2 pi / n))
    Subtracting: sin(t + pi/n) = (c^2 - b^2) / (4 R^2 sin(pi/n)).
    """
    b2 = s * s + H * H
    c2 = (a + s) ** 2 + H * H
    R = a / (2 * math.sin(math.pi / n))
    k = (c2 - b2) / (4 * R * R * math.sin(math.pi / n))
    states = []
    for phi in (math.asin(k), math.pi - math.asin(k)):
        t = phi - math.pi / n
        h2 = b2 - 2 * R * R * (1 - math.cos(t))
        h = math.sqrt(h2) if h2 > 0 else 0.0
        states.append((math.degrees(t), h))
    return math.sqrt(b2), math.sqrt(c2), R, states


def plot(shapes, out_svg):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9, 5.4))
    labels = {CUT: "Cut", MOUNTAIN: "Mountain fold", VALLEY: "Valley fold"}
    seen = set()
    for i in (0, 1, 2, 4, 3):
        role = ROLE_BY_INDEX[i]
        for p, q in segments(shapes[i]):
            lab = labels[role] if role not in seen else None
            seen.add(role)
            ax.plot([p[0], q[0]], [p[1], q[1]], color=COLORS[role], lw=1.1, label=lab)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=3, frameon=False, fontsize=8)
    plt.tight_layout()
    fig.savefig(out_svg, bbox_inches="tight")
    print(f"Saved {out_svg}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("file", nargs="?", default=DEFAULT_FILE)
    ap.add_argument("--out", default=DEFAULT_OUT, help="folder for the pattern SVG")
    ap.add_argument("--n", type=int, default=6, help="polygon sides (6 for our hexagonal tower)")
    args = ap.parse_args()

    shapes = read_shapes(args.file)
    a, H, s, stages = measure(shapes)
    b, c, R, states = kresling_states(a, H, s, args.n)
    deployed = max(states, key=lambda st: st[1])
    folded = min(states, key=lambda st: st[1])

    print(f"Stages: {stages}, polygon sides n = {args.n}")
    print(f"Panel sides: a = {a:.1f} mm, b = {b:.1f} mm, c = {c:.1f} mm")
    print(f"Flat stage height {H:.1f} mm, vertex offset {s:.1f} mm, polygon radius R = {R:.1f} mm")
    print(f"Deployed: twist {deployed[0]:.1f} deg, height {deployed[1]:.1f} mm per stage")
    print(f"Folded:   twist {folded[0]:.1f} deg, height {folded[1]:.1f} mm per stage")
    print(f"Twist between states: {folded[0] - deployed[0]:.1f} deg per stage")
    print(f"Deployed tower height (rigid panels): {stages * deployed[1]:.0f} mm")

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    plot(shapes, out / "kresling_pattern_ABAB.svg")


if __name__ == "__main__":
    main()
