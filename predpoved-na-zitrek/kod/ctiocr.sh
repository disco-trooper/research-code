#!/bin/bash
# listy (složka djvu) -> výřezy -> tři rozpoznání textu; navazuje po přerušení. Použití: ctiocr.sh listy vyrezy
cd "$(dirname "$0")/.." ; export UV_CACHE_DIR=/tmp/uv-cache OMP_THREAD_LIMIT=1
nice -n 15 uv run --with pillow --with numpy python kod/vyrez.py "$1" "$2"
nice -n 15 data/nastroje/vision "$2"/*.png; nice -n 15 data/nastroje/vision "$2"/*.jpg
for f in "$2"/*.png; do [ -s "${f%.png}.tes.txt" ] || nice -n 15 tesseract "$f" "${f%.png}.tes" --psm 6 -l eng >/dev/null 2>&1; done
