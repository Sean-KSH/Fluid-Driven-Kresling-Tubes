"""Build each report figure as its own file, at the size it has in the report.

    python docs/figures/export_figures.py

Writes docs/figures/export/<name>.pdf (vector) and <name>.png (300 dpi).
Needs pdflatex and pdftoppm (poppler).
"""

import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent
OUT = HERE / "export"

# name -> (figure source, width the figure is laid out at)
FIGURES = {
    "fig1_cut_pattern": ("fig_pattern.tex", "7in"),
    "fig2_energy_model": ("fig_energy.tex", "7in"),
    "fig3_control_circuit": ("fig_schematic.tex", "3.375in"),
    "fig4_fluid_loop": ("fig_hydraulic.tex", "3.375in"),
    "fig5_pump_curve": ("fig_pump.tex", "3.375in"),
}

PREAMBLE = r"""\documentclass[10pt,border=4pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage{mathptmx}
\usepackage{amsmath}
\usepackage{xcolor}
\usepackage{tikz}
\usepackage[americanresistors]{circuitikz}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18}
\usepgfplotslibrary{groupplots}
\usetikzlibrary{arrows.meta}
\definecolor{cutcolor}{RGB}{40,140,60}
\definecolor{mountaincolor}{RGB}{200,40,40}
\definecolor{valleycolor}{RGB}{35,70,200}
\definecolor{plotblue}{RGB}{31,80,170}
\definecolor{plotred}{RGB}{190,45,40}
"""


def main():
    OUT.mkdir(exist_ok=True)
    for name, (src, width) in FIGURES.items():
        tex = PREAMBLE + ("\\setlength{\\columnwidth}{%s}\\setlength{\\textwidth}{%s}\n"
                          "\\begin{document}\n\\input{figures/%s}\n\\end{document}\n" % (width, width, src))
        with tempfile.TemporaryDirectory() as tmp:
            job = Path(tmp) / name
            job.with_suffix(".tex").write_text(tex)
            # run from docs/ so figures/... and ../vpp_pump_test/... paths resolve as in the report
            r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                                "-output-directory", tmp, str(job.with_suffix(".tex"))],
                               cwd=DOCS, capture_output=True, text=True)
            if r.returncode != 0:
                print(r.stdout[-2000:])
                raise SystemExit("pdflatex failed on " + name)
            shutil.copy(job.with_suffix(".pdf"), OUT / (name + ".pdf"))
        subprocess.run(["pdftoppm", "-png", "-r", "300", "-singlefile",
                        str(OUT / (name + ".pdf")), str(OUT / name)], check=True)
        print("wrote", OUT / (name + ".pdf"), "and .png")


if __name__ == "__main__":
    main()
