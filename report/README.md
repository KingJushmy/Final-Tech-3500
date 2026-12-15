# Report Compilation Instructions

This directory contains the CHAINS-model LaTeX report (`main.tex`) and bibliography (`references.bib`).

## Option 1: Overleaf (Recommended if no local TeX distribution is installed)
1. Upload `main.tex` and `references.bib` to a new Overleaf project.
2. Fill in the author/contributor names, live deployed URL, GitHub repository URL, and exact midterm baseline metrics in Table II.
3. Click **Recompile** to generate the PDF.

## Option 2: Local `pdflatex` + `bibtex` (MiKTeX / TeX Live)
```powershell
cd report
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```
