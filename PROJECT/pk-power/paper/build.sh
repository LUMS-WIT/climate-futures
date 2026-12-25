#!/bin/bash
cd "$(dirname "$0")"
python3 prep.py term_paper.md /tmp/tp_build.md html
pandoc /tmp/tp_build.md -f markdown-implicit_figures -t html5 -s --mathml -c paper.css -o /tmp/tp.html
cp paper.css /tmp/ && rm -rf /tmp/figs && cp -r figs /tmp/
google-chrome --headless --no-sandbox --disable-gpu --no-pdf-header-footer --print-to-pdf="$1" /tmp/tp.html 2>/dev/null
pdfinfo "$1" | grep Pages
