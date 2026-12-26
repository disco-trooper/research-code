#!/bin/sh
# Veřejná data PISA 2018 (OECD, bez registrace). Už stažené soubory se nestahují znovu.
set -eu
cd "$(dirname "$0")"; mkdir -p ../data/sav ../vysledky; cd ../data
for f in PISA2018_CODEBOOK.xlsx SPSS_STU_QQQ.zip SPSS_STU_COG.zip; do
  [ -s "$f" ] || { curl -sSfL --retry 3 -o "$f.part" "https://webfs.oecd.org/pisa2018/$f"; mv "$f.part" "$f"; sleep 2; }
done
for f in SPSS_STU_QQQ.zip SPSS_STU_COG.zip; do unzip -nqj "$f" '*.sav' -d sav; done
shasum -a 256 PISA2018_CODEBOOK.xlsx SPSS_STU_QQQ.zip SPSS_STU_COG.zip > ../vysledky/sha256.txt
