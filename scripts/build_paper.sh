#!/usr/bin/env bash
# Build the paper PDF from paper/latex/redline.tex (needs a LaTeX distribution: TeX Live or MiKTeX).
# If Ghostscript is installed, the PDF is recompressed (300 dpi images) so GitHub can preview it.
set -euo pipefail
cd "$(dirname "$0")/../paper/latex"
for i in 1 2; do pdflatex -interaction=nonstopmode -halt-on-error redline.tex > build.log; done
GS=$(command -v gs || command -v gswin64c || command -v mgs || true)
if [ -n "$GS" ]; then
  MSYS_NO_PATHCONV=1 "$GS" -q -dNOPAUSE -dBATCH -dSAFER -sDEVICE=pdfwrite -dCompatibilityLevel=1.5 \
    -dPDFSETTINGS=/printer -dDetectDuplicateImages=true -sOutputFile=../redline_paper.pdf redline.pdf
else
  cp redline.pdf ../redline_paper.pdf
fi
echo "wrote paper/redline_paper.pdf"
