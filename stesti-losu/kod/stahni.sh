#!/bin/sh
# Stáhne zápasy a žebříčky (bez souborů se jmény hráčů) do data/surova. Jeden proud, nejvýš jeden soubor za sekundu.
set -e
cd "$(dirname "$0")/../data/surova"
V=8ac86f7c62889b5d5c4cfec4c6403edcb8c5d993
A=https://huggingface.co
D=datasets/Aneeshers/tennis-sackmann-archive
curl -sS --fail "$A/api/$D/tree/$V?recursive=1" -o ../strom.json
jq -r '.[] | select(.type=="file") | .path' ../strom.json | grep -E '^(atp|wta)/.*(matches|rankings).*csv$' | grep -vE 'doubles|amateur' |
  while read -r f; do [ -s "$(basename "$f")" ] || printf 'url="%s/%s/resolve/%s/%s"\noutput="%s"\n' "$A" "$D" "$V" "$f" "$(basename "$f")"; done > ../stahni.cfg
[ ! -s ../stahni.cfg ] || curl -sSL --fail --retry 3 --rate 60/m -K ../stahni.cfg
shasum -a 256 *.csv > ../../soucty.sha256
