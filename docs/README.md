# Project documents

## [Final report](CEE345_Final_Report.pdf)

The report draft, written in LaTeX as a two-column research paper. Edit [`CEE345_Final_Report.tex`](CEE345_Final_Report.tex) and rebuild the PDF from this folder with `latexmk -pdf CEE345_Final_Report.tex`. The figures are the images in [`../drawings/png/`](../drawings/png) (F-1, F-3, F-4, E-1, H-1, T-1). For Overleaf, upload the .tex file and put those PNGs in a folder named `figures/`; the .tex looks in both places. Blue text in the PDF is a placeholder and red italic text is guidance; both are defined at the top of the .tex file.

## Starting documents

These are the documents we started the project with. They are kept as originally written.

### [Project proposal](CEE345_Project_Proposal.pdf)

"Self Deployable Origami inspired AI Data Centers for Space," submitted October 27, 2026 (Sean Kim, Mark Nyevgen, Joshua Song; Origami Engineering CEE345/CEE545, Professor G. H. Paulino).

**Note:** the proposal no longer matches our current design. It proposed Miura-ori patterns for the deployable radiator. We have since switched to Kresling cells, which this repository covers.

### [Bill of materials](CEE345_BOM.pdf)

**Note:** this BOM is out of date. It still lists parts for the full thermal testbed (thermistors, a heat source, pressure and flow sensors), and we haven't settled how the heat exchange will work yet. For the parts in use right now, see the hardware table in the [main README](../README.md#hardware).
