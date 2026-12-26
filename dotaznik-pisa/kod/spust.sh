#!/bin/sh
# Celá zkouška od stažení po výsledky/zkouska.json. Hlavní výpočet tu záměrně není.
set -e
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
nice -n 15 sh 00_stahni.sh
for s in 01_nacti 02_zkouska; do echo "== $s"; nice -n 15 uv run --project . python $s.py; done
