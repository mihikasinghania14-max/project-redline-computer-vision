#!/usr/bin/env bash
# Build the paper PDF from paper/latex/redline.tex (needs a LaTeX distribution: TeX Live or MiKTeX).
set -euo pipefail
cd "$(dirname "$0")/../paper/latex"
for i in 1 2; do pdflatex -interaction=nonstopmode -halt-on-error redline.tex > build.log; done
cp redline.pdf ../redline_paper.pdf
echo "wrote paper/redline_paper.pdf"
