"""Pump curve: what each PWM duty gives in RPM, from a duty sweep log.

  python pump_curve.py                      (uses the newest sweep in logs/)
  python pump_curve.py logs/pump_curve_duty_rpm_20261203_182355.csv
  python pump_curve.py --compare            (overlays every sweep in logs/)

Makes, next to the log:
  <name>.png        RPM and duty over time, and the duty-to-RPM curve
  <name>_fit.json   idle speed, the straight-line fit, and the top speed

The straight-line fit covers the range where speed follows duty. Use it to
pick a duty for a target RPM:  duty = (rpm - intercept) / slope.

Needs numpy and matplotlib (Anaconda has both).
"""

import csv
import glob
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RATED_MIN_RPM, RATED_MAX_RPM = 2500, 4500   # Alphacool VPP Apex datasheet


def load(path):
    rows, notes = [], []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r.get("rpm"):
                try:
                    rows.append({k: float(r[k]) for k in ("time_ms", "target_pct", "duty_pct", "tach_hz", "rpm")})
                except ValueError:
                    pass
            elif r.get("note"):
                notes.append(r["note"])
    return rows, notes


def settled(v):
    """Keep only readings that have settled. The reference is the median of
    the last three readings in the step; anything more than 1% (or 10 RPM)
    away from it is the pump still speeding up or slowing down. This matters
    at the first step: the pump runs at full speed while the Arduino resets."""
    if len(v) < 3:
        return v
    tail = sorted(v[-3:])[1]
    tol = max(10.0, 0.01 * tail)
    kept = [x for x in v if abs(x - tail) <= tol]
    return kept or v


def steps_from(rows):
    """Settled rows for each duty step: the ramp has reached the step, the
    first second after reaching it is skipped, and readings still changing
    are dropped (see settled)."""
    steps, seen = {}, {}
    for r in rows:
        if abs(r["duty_pct"] - r["target_pct"]) > 0.05:
            continue
        t = r["target_pct"]
        seen[t] = seen.get(t, 0) + 1
        if seen[t] == 1:
            continue
        steps.setdefault(t, []).append(r["rpm"])
    out = []
    for t in sorted(steps):
        v = settled(steps[t])
        m = sum(v) / len(v)
        sd = math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1)) if len(v) > 1 else 0.0
        out.append({"duty_pct": t, "mean_rpm": m, "std_rpm": sd, "min_rpm": min(v),
                    "max_rpm": max(v), "samples": len(v)})
    return out


def fit_curve(steps):
    """Idle speed at 0%, a straight line over the range where speed follows
    duty, and the plateau where it stops rising."""
    import numpy as np
    pts = [s for s in steps if s["duty_pct"] > 0]
    idle = next((s["mean_rpm"] for s in steps if s["duty_pct"] == 0), None)
    if len(pts) < 3:
        return {"idle_rpm": idle}

    slopes = [(b["mean_rpm"] - a["mean_rpm"]) / (b["duty_pct"] - a["duty_pct"])
              for a, b in zip(pts, pts[1:])]
    # Typical rising slope, ignoring flat steps at the bottom or top.
    rising = sorted(s for s in slopes if s > 0.3 * max(slopes))
    typical = rising[len(rising) // 2]
    # The linear range is the longest run of steps that rise at about that slope.
    good = [0.6 * typical <= s <= 1.6 * typical for s in slopes]
    best, run_start = (0, 0), None
    for i, g in enumerate(good + [False]):
        if g and run_start is None:
            run_start = i
        elif not g and run_start is not None:
            if i - run_start > best[1] - best[0]:
                best = (run_start, i)
            run_start = None
    start, end = best[0], best[1] + 1      # point indices: pts[start:end]
    lin = pts[start:end]
    x = np.array([s["duty_pct"] for s in lin])
    y = np.array([s["mean_rpm"] for s in lin])
    slope, intercept = np.polyfit(x, y, 1)
    resid = y - (slope * x + intercept)
    fit = {"idle_rpm": idle,
           "linear_fit": {"slope_rpm_per_pct": float(slope), "intercept_rpm": float(intercept),
                          "range_pct": [float(x[0]), float(x[-1])],
                          "max_residual_rpm": float(np.max(np.abs(resid)))}}
    plateau = pts[end:]
    if plateau:
        fit["top_rpm"] = sum(s["mean_rpm"] for s in plateau) / len(plateau)
        fit["saturates_at_pct"] = plateau[0]["duty_pct"]
    else:
        fit["top_rpm"] = pts[-1]["mean_rpm"]
        fit["saturates_at_pct"] = None
    return fit


def plot(path, rows, steps, fit):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    t0 = rows[0]["time_ms"]
    ts = [(r["time_ms"] - t0) / 1000.0 for r in rows]
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 8.5), gridspec_kw={"height_ratios": [1, 1.4]})

    ax1.plot(ts, [r["rpm"] for r in rows], color="tab:blue", lw=1.6, label="RPM")
    ax1.set_ylabel("Pump speed (RPM)", color="tab:blue")
    ax1.set_xlabel("Time (s)")
    ax1.grid(alpha=0.3)
    axd = ax1.twinx()
    axd.step(ts, [r["duty_pct"] for r in rows], where="post", color="tab:orange", lw=1.2, label="duty")
    axd.set_ylabel("PWM duty (%)", color="tab:orange")
    axd.set_ylim(-5, 105)
    ax1.set_title("Duty sweep over time")

    d = [s["duty_pct"] for s in steps]
    m = [s["mean_rpm"] for s in steps]
    lo = [s["mean_rpm"] - s["min_rpm"] for s in steps]
    hi = [s["max_rpm"] - s["mean_rpm"] for s in steps]
    ax2.errorbar(d, m, yerr=[lo, hi], fmt="o", color="tab:blue", capsize=3, ms=6,
                 label="measured (mean, min to max)")
    lf = fit.get("linear_fit")
    if lf:
        a, b = lf["range_pct"]
        xs = [a, b]
        ax2.plot(xs, [lf["slope_rpm_per_pct"] * x + lf["intercept_rpm"] for x in xs], "--",
                 color="tab:gray", lw=1.4,
                 label="fit %g to %g%%: RPM = %.1f x duty + %.0f"
                 % (a, b, lf["slope_rpm_per_pct"], lf["intercept_rpm"]))
    if fit.get("saturates_at_pct") is not None:
        ax2.axhline(fit["top_rpm"], color="tab:red", lw=1, ls=":",
                    label="top speed %.0f RPM from %g%% up" % (fit["top_rpm"], fit["saturates_at_pct"]))
    ax2.axhspan(RATED_MIN_RPM, RATED_MAX_RPM, color="tab:green", alpha=0.07,
                label="datasheet range %d to %d RPM" % (RATED_MIN_RPM, RATED_MAX_RPM))
    for s in steps:
        ax2.annotate("%.0f" % s["mean_rpm"], (s["duty_pct"], s["mean_rpm"]), textcoords="offset points",
                     xytext=(0, 9), ha="center", fontsize=8)
    ax2.set_xlabel("PWM duty (%)")
    ax2.set_ylabel("Pump speed (RPM)")
    ax2.set_xlim(-5, 105)
    ax2.set_xticks(range(0, 101, 10))
    ax2.set_title("Pump curve: duty to RPM (VPP Apex)")
    ax2.grid(alpha=0.3)
    ax2.legend(fontsize=8, loc="lower right")

    fig.tight_layout()
    png = os.path.splitext(path)[0] + ".png"
    fig.savefig(png, dpi=150)
    plt.close(fig)
    return png


def analyze(path):
    rows, notes = load(path)
    if not rows:
        sys.exit("No data rows in " + path)
    steps = steps_from(rows)
    fit = fit_curve(steps)
    fit["source_log"] = os.path.basename(path)
    fit["steps"] = steps

    print("\nPump curve from %s" % os.path.basename(path))
    print("  duty %    mean RPM   +/- std   samples")
    for s in steps:
        print("  %6.0f   %9.0f   %7.1f   %d" % (s["duty_pct"], s["mean_rpm"], s["std_rpm"], s["samples"]))
    if fit.get("idle_rpm") is not None:
        print("\nIdle at 0%%: %.0f RPM (0%% does not stop the pump)" % fit["idle_rpm"])
    lf = fit.get("linear_fit")
    if lf:
        print("Linear from %g to %g%%: RPM = %.2f x duty + %.1f  (worst point off by %.0f RPM)"
              % (lf["range_pct"][0], lf["range_pct"][1], lf["slope_rpm_per_pct"],
                 lf["intercept_rpm"], lf["max_residual_rpm"]))
        print("  so for a target speed: duty = (RPM - %.1f) / %.2f" % (lf["intercept_rpm"], lf["slope_rpm_per_pct"]))
    if fit.get("saturates_at_pct") is not None:
        print("Stops rising at %g%%: top speed %.0f RPM (datasheet max %d)"
              % (fit["saturates_at_pct"], fit["top_rpm"], RATED_MAX_RPM))

    json_path = os.path.splitext(path)[0] + "_fit.json"
    with open(json_path, "w") as f:
        json.dump(fit, f, indent=2)
    try:
        png = plot(path, rows, steps, fit)
        print("\nSaved %s and %s" % (os.path.basename(png), os.path.basename(json_path)))
    except ImportError:
        print("\nmatplotlib is not installed, so no plot. Saved %s" % os.path.basename(json_path))
    return fit


def compare(paths):
    """Overlay several sweeps to check that the curve repeats."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9, 5.5))
    rows_out = []
    for k, path in enumerate(paths):
        rows, _ = load(path)
        steps = steps_from(rows)
        fit = fit_curve(steps)
        name = os.path.basename(path).replace("pump_curve_duty_rpm_", "").replace(".csv", "")
        lf = fit.get("linear_fit", {})
        lab = name
        if lf:
            lab += ": %.1f x duty + %.0f, top %.0f RPM" % (lf["slope_rpm_per_pct"], lf["intercept_rpm"], fit["top_rpm"])
        ax.plot([s["duty_pct"] for s in steps], [s["mean_rpm"] for s in steps], "o-", ms=5, lw=1.2,
                label=lab, alpha=0.85)
        rows_out.append((name, steps))
    ax.axhspan(RATED_MIN_RPM, RATED_MAX_RPM, color="tab:green", alpha=0.07,
               label="datasheet range %d to %d RPM" % (RATED_MIN_RPM, RATED_MAX_RPM))
    ax.set_xlabel("PWM duty (%)")
    ax.set_ylabel("Pump speed (RPM)")
    ax.set_xticks(range(0, 101, 10))
    ax.set_xlim(-5, 105)
    ax.grid(alpha=0.3)
    ax.set_title("Pump curve repeatability: %d sweeps" % len(paths))
    ax.legend(fontsize=8, loc="lower right")
    fig.tight_layout()
    out = os.path.join(os.path.dirname(os.path.abspath(paths[-1])), "pump_curve_comparison.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)

    duties = sorted({s["duty_pct"] for _, st in rows_out for s in st})
    print("\n  duty %   " + "  ".join("%14s" % n for n, _ in rows_out) + "   spread")
    for d in duties:
        vals = [next((s["mean_rpm"] for s in st if s["duty_pct"] == d), float("nan")) for _, st in rows_out]
        good = [v for v in vals if v == v]
        print("  %6.0f   " % d + "  ".join("%14.0f" % v for v in vals) +
              "   %5.0f" % (max(good) - min(good) if good else float("nan")))
    print("\nSaved " + os.path.basename(out))
    return out


def newest_sweep():
    logs = [p for p in glob.glob(os.path.join(HERE, "logs", "pump_curve_*.csv"))
            if not p.endswith("_summary.csv")]
    return max(logs, key=os.path.getmtime) if logs else None


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--compare":
        paths = sys.argv[2:] or sorted(p for p in glob.glob(os.path.join(HERE, "logs", "pump_curve_*.csv"))
                                       if not p.endswith("_summary.csv"))
        compare(paths)
        sys.exit()
    path = sys.argv[1] if len(sys.argv) > 1 else newest_sweep()
    if not path:
        sys.exit("No sweep log found in logs/. Run a sweep first, or give a log file.")
    analyze(path)
