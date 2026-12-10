# Fabrication: Kresling tower

![Kresling pattern](../drawings/png/F-1_kresling_pattern.png)

| File | What it is |
|---|---|
| [`Kresling_Array_Option_3_ABAB.studio3`](Kresling_Array_Option_3_ABAB.studio3) | The Silhouette Studio file used on the Silhouette Cameo 4 from the course labs, which cut the outline and scored the fold lines in the acetate sheet. We then folded, assembled, and epoxy-coated the tower by hand. For this proof of concept we did not use a laser cutter; that is the next step. |
| [`kresling_geometry.py`](kresling_geometry.py) | Reads the cut file, prints the folded geometry, and saves a preview SVG |
| [`kresling_energy.py`](kresling_energy.py) | Bar-and-hinge style energy model of one stage: energy and pressure against height (report Fig. 2), plus the course checks (Maekawa, Kawasaki, Lang's two-state rule) |
| [`KreslingCap.SLDPRT`](KreslingCap.SLDPRT), [`KreslingCap.STL`](KreslingCap.STL) | End cap CAD (SolidWorks part and STL) |
| [`kresling_pattern_ABAB.svg`](kresling_pattern_ABAB.svg) | Preview of the pattern made by the script. It is not to scale, so cut from the .studio3 file. |

## The pattern

Four hexagonal (n = 6) Kresling stages on one sheet, with adjacent stages of opposite handedness (A, B, A, B). The sheet has a glue tab along one side and tabs along both ends, and two separate hexagonal end caps close the tower.

- Green: cut. Red: mountain folds (polygon edges and short diagonals). Blue: valley folds (long diagonals).
- Panel sides: a = 25.4 mm (polygon edge), b = 33.6 mm, c = 48.1 mm.
- Each stage is 31.8 mm tall in the flat sheet, with a 10.7 mm sideways offset between its top and bottom vertices.
- The flat sheet is about 167 mm × 153 mm.

## Folded geometry

`python fabrication/kresling_geometry.py` solves the rigid-panel Kresling equations for the heights where the panels fit without stretching:

| State | Twist | Height per stage |
|---|---|---|
| Deployed | 37.3° | 29.4 mm |
| Folded | 82.7° | about 0 (folds flat) |

Each stage twists 45.4° between the two states, and the deployed tower is about 117 mm tall with rigid panels. Between those two states the panels have to strain, which is what can make each stage bistable. Because the stages alternate handedness, their twists cancel when all four fold together, so the end caps don't rotate relative to each other.

The real acetate tower will differ: the panels bend, and the folded height depends on the sheet thickness and how tightly the creases close.

## Bistability

`python fabrication/kresling_energy.py` treats the panel diagonals as bars and finds, for each stage height, the twist with the least stretching energy. The energy is zero at the flat and deployed heights with a barrier at about 21 mm, and the pressure needed to open a stage peaks at about 16 mm and then drops, so a stage should snap open once that pressure is passed. Fold stiffness is left out, so only the shape of the curves is meaningful. All 15 interior vertices of the pattern satisfy developability, Maekawa (M - V = 2), and Kawasaki.
