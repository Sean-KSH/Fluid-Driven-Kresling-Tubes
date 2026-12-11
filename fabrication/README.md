# Fabrication: Kresling tower

![Kresling pattern](../drawings/png/F-1_kresling_pattern.png)

| File | What it is |
|---|---|
| [`Kresling_Array_Option_3_ABAB.studio3`](Kresling_Array_Option_3_ABAB.studio3) | The Silhouette Studio file used on the Silhouette Cameo 4 from the course labs, which cut the outline and scored the fold lines in the acetate sheet. We then folded, glued, and epoxy-coated the tube by hand. |
| [`kresling_geometry.py`](kresling_geometry.py) | Reads the cut file, prints the folded geometry, and saves a preview SVG |
| [`kresling_energy.py`](kresling_energy.py) | Simplified bar model of one stage (energy and pressure against height), plus the course checks (Maekawa, Kawasaki, Lang's two-state rule). This was an early check; the final report uses MERLIN instead. |
| [`KreslingCap.SLDPRT`](KreslingCap.SLDPRT), [`KreslingCap.STL`](KreslingCap.STL) | End cap CAD (SolidWorks part and STL) |
| [`kresling_pattern_ABAB.svg`](kresling_pattern_ABAB.svg) | Preview of the pattern made by the script. It is not to scale, so cut from the .studio3 file. |

## The pattern

Four hexagonal (n = 6) Kresling stages on one sheet, with adjacent stages of opposite handedness (A, B, A, B). The sheet has a glue tab along one side and tabs along both ends, and two separate hexagonal end caps close the tower.

- Green: cut. Red: mountain folds (polygon edges and short diagonals). Blue: valley folds (long diagonals).
- Panel sides: a = 25.4 mm (polygon edge), b = 33.6 mm, c = 48.1 mm.
- Each stage is 31.8 mm tall in the flat sheet, with a 10.7 mm sideways offset between its top and bottom vertices.
- The flat sheet is about 167 mm × 153 mm.

## Folded geometry

The final report uses the rigid-panel design equations from the Kresling labs, which give a deployed stage height of about 29.3 mm, a folded stage height of about 4.3 mm, and a twist of about 44° between the two states. The deployed tube is about 117 mm tall with rigid panels.

`python fabrication/kresling_geometry.py` solves the same rigid-panel problem exactly from the measured crease lengths. It gives a deployed height of 29.4 mm at a twist of 37.3°, and a folded height near zero at 82.7°. The folded height is very sensitive to the crease lengths, so a 0.1 mm change in the long diagonal moves it by several millimeters, which is why the two methods differ there.

The built tube does not reach either folded height. Once cured, the epoxy holds the creases partly open, so its most folded state is about 60 mm between the end caps. Because the stages alternate handedness, their twists cancel when all four move together, so the end caps don't rotate relative to each other.

## Bistability

`python fabrication/kresling_energy.py` treats the panel diagonals as bars and finds, for each stage height, the twist with the least stretching energy. The energy is zero at the folded and deployed heights with a barrier at about 21 mm, and the pressure needed to open a stage peaks at about 16 mm and then drops, so a stage should snap open once that pressure is passed. Fold stiffness is left out, so only the shape of the curves is meaningful. All 15 interior vertices of the pattern satisfy developability, Maekawa (M - V = 2), and Kawasaki.
