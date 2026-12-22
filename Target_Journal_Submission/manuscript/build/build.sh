#!/bin/bash
# Build all documents from the result files. Needs python (pandas), node with docx, LibreOffice with the math package.
# bash build.sh <python> <soffice command>
set -e; cd "$(dirname "$0")"; PY=${1:-python}; SO=${2:-soffice}; export NODE_PATH=${NODE_PATH:-$(npm root -g)}
$PY content.py; $PY supplement.py; node render.js content.json ../Final_Manuscript.docx; node render.js cover.json ../cover_letter.docx; node render.js highlights_doc.json ../Highlights.docx; node render.js supplement.json ../../supplementary/Supplementary_Material.docx
(cd .. && $SO --headless --convert-to pdf Final_Manuscript.docx >/dev/null); (cd ../../supplementary && $SO --headless --convert-to pdf Supplementary_Material.docx >/dev/null)
rm -rf __pycache__; mkdir -p ../../figures ../../tables; cp ../../results/figures/* ../../figures/; cp ../../results/tables/*.csv ../../tables/; echo built
