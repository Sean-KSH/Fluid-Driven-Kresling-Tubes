"""Bar-and-hinge style energy landscape for one stage of our Kresling tower.

Each stage is modeled as a top hexagon that can rise by h and twist by theta
over a fixed bottom hexagon. The panel diagonals b and c are treated as axial
bars with stiffness EA, and the polygon edges stay rigid. For each height we
pick the twist that minimizes the stretching energy, which is how the panels
"choose" a path between the two stable states. Fold (hinge) stiffness is
ignored, so the barrier here comes only from panel stretching.

The pressure needed to hold a height follows P = (dU/dh) / (dV/dh), with the
stage volume from the prismatoid formula V = h/6 (A_top + A_bot + 4 A_mid),
which is exact because all vertices lie in the two end planes.

    python fabrication/kresling_energy.py

Saves drawings/png/F-3_kresling_energy.png and prints the class checks.
"""

import math
from pathlib import Path

import numpy as np

n = 6
a = 25.4                     # polygon edge (mm)
H_flat, s = 31.8, 10.73      # stage height and vertex offset in the flat sheet (mm)
b0 = math.hypot(s, H_flat)   # short diagonal
c0 = math.hypot(a + s, H_flat)
R = a / (2 * math.sin(math.pi / n))
OUT = Path(__file__).resolve().parent.parent / "drawings" / "png" / "F-3_kresling_energy.png"


def bars(h, t):
    b = np.sqrt(h**2 + 2 * R**2 * (1 - np.cos(t)))
    c = np.sqrt(h**2 + 2 * R**2 * (1 - np.cos(t + 2 * np.pi / n)))
    return b, c


def energy(h, t):
    """Stretching energy per unit EA, summed over the 2n bars, in mm."""
    b, c = bars(h, t)
    return n * 0.5 * ((b - b0) ** 2 / b0 + (c - c0) ** 2 / c0)


def poly_area(pts):
    x, y = pts[:, 0], pts[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def volume(h, t):
    k = np.arange(n)
    bot = np.c_[R * np.cos(2 * np.pi * k / n), R * np.sin(2 * np.pi * k / n)]
    top = np.c_[R * np.cos(2 * np.pi * k / n + t), R * np.sin(2 * np.pi * k / n + t)]
    # midsection: midpoints of the lateral edges, b (bottom k to top k) and c (bottom k+1 to top k)
    mid = []
    for i in range(n):
        mid.append((bot[i] + top[i]) / 2)
        mid.append((bot[(i + 1) % n] + top[i]) / 2)
    mid = np.array(mid)
    return h / 6 * (poly_area(top) + poly_area(bot) + 4 * poly_area(mid))


def main():
    hs = np.linspace(0.0, 33.0, 661)
    ts = np.radians(np.linspace(0, 120, 4801))
    U, T = [], []
    for h in hs:
        e = energy(h, ts)
        i = int(np.argmin(e))
        U.append(e[i]); T.append(ts[i])
    U, T = np.array(U), np.array(T)
    V = np.array([volume(h, t) for h, t in zip(hs, T)])
    dU, dV = np.gradient(U, hs), np.gradient(V, hs)
    P = np.where(dV > 1e-9, dU / dV, np.nan)   # per unit EA, 1/mm^2

    ib = int(np.argmax(U[(hs > 1) & (hs < 28)])) + int(np.argmax(hs > 1))
    ip = int(np.nanargmax(np.where((hs > 0.5) & (hs < hs[ib]), P, np.nan)))
    hd = hs[np.argmin(np.where(hs > 20, U, np.inf))]

    # Course checks (Lang's Kresling design rules from Labs 6-7 and the vertex theorems)
    H1, H0 = hd, 0.0
    lhs = abs((H1 / a) ** 2 - (H0 / a) ** 2)
    print(f"Rest diagonals b0 = {b0:.2f} mm, c0 = {c0:.2f} mm, R = {R:.2f} mm")
    print(f"Stable heights: 0 mm and {hd:.1f} mm; twist at deployed {math.degrees(T[np.argmin(np.abs(hs-hd))]):.1f} deg")
    print(f"Energy barrier at h = {hs[ib]:.1f} mm, U/EA = {U[ib]:.4f} mm")
    print(f"Peak pressure (snap-through) at h = {hs[ip]:.1f} mm")
    print(f"Lang two-state check: |(H/b)^2 - (H0/b)^2| = {lhs:.3f} <= cot^2(pi/n) = {1/math.tan(math.pi/n)**2:.3f}")
    A = math.degrees(math.acos((b0**2 + c0**2 - a**2) / (2 * b0 * c0)))
    B = math.degrees(math.acos((a**2 + c0**2 - b0**2) / (2 * a * c0)))
    C = 180 - A - B
    print(f"Panel angles: {A:.1f}, {B:.1f}, {C:.1f} deg; vertex sum = {2*(A+B+C):.0f} deg; "
          f"Kawasaki alternating sum = {A - B + C - A + B - C:.0f}")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 2.7))
    ax1.plot(hs, U, color="#1f3fd6")
    ax1.axvline(hs[ib], color="0.6", ls=":", lw=1)
    ax1.set_xlabel("Stage height h (mm)"); ax1.set_ylabel("Stretching energy U/EA (mm)")
    ax1.set_title("(a) Energy of one stage", fontsize=9)
    ax1.annotate("folded", (0, 0), (1, U.max() * 0.08), fontsize=8)
    ax1.annotate("deployed", (hd, 0.001), (hd - 6, U.max() * 0.2), fontsize=8, ha="center", arrowprops=dict(arrowstyle="->", lw=0.7))
    ax1.annotate("barrier", (hs[ib], U[ib]), (hs[ib] - 7, U[ib] * 1.25), fontsize=8, ha="center", arrowprops=dict(arrowstyle="->", lw=0.7))
    ax2.plot(hs, P / np.nanmax(P[hs < hs[ib]]), color="#d62728")
    ax2.axhline(0, color="0.6", lw=0.8)
    ax2.axvline(hs[ip], color="0.6", ls=":", lw=1)
    ax2.set_ylim(-1.6, 1.2)
    ax2.set_xlabel("Stage height h (mm)"); ax2.set_ylabel(r"$P / P_{\mathrm{up}}$")
    ax2.set_title("(b) Pressure needed, Eq. (1)", fontsize=9)
    for ax in (ax1, ax2):
        ax.tick_params(labelsize=8); ax.xaxis.label.set_size(8); ax.yaxis.label.set_size(8)
        ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(OUT, dpi=250)
    print(f"Saved {OUT}")


if __name__ == "__main__":
    main()
