#!/bin/sh
# Spouštěč s omezením na dvě jádra: kod/spust.sh beh.py --ostry | zkouska.py | druhy.py | testy
cd "$(dirname "$0")/.."
export POLARS_MAX_THREADS=2 VECLIB_MAXIMUM_THREADS=2 OPENBLAS_NUM_THREADS=2 NUMBA_NUM_THREADS=2
[ "$1" = testy ] && exec nice -n 15 uv run pytest -q kod
exec nice -n 15 uv run python "kod/$1" $2
