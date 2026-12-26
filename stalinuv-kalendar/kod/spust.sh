#!/bin/sh
# Celá zkouška od stažení po výsledky. Hlavní výpočet tu záměrně není.
# data/mesta.csv chybí? Stáhnout https://download.geonames.org/export/dump/cities500.zip a předat cities500.txt kroku 02.
set -e
cd "$(dirname "$0")"
export UV_CACHE_DIR=/tmp/uv-cache OPENBLAS_NUM_THREADS=4 VECLIB_MAXIMUM_THREADS=4
nice -n 15 sh 00_stahni.sh
for s in 01_pokryti 02_seznam 03_dny 04_zkouska; do echo "== $s"; nice -n 15 uv run --project . $s.py; done
