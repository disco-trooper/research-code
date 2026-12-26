#!/bin/bash
# Zopakuje výpočetní část zkoušky z uložených dat (bez hledání na webu). Hlavní výpočet zde není.
set -e; cd "$(dirname "$0")/.."; export UV_CACHE_DIR=${UV_CACHE_DIR:-/tmp/uv-cache}
bash kod/01_stahni.sh
for s in 02_vyber_mest 03_pouzitelna 05_simulace 06_vzorek_starostu 10_uplnost 12_porovnej_protokoly; do echo "== $s"; nice -n 15 uv run --project kod kod/$s.py; done
