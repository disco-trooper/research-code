#!/bin/bash
# stáhne vylosované listy jedním proudem s pauzou 1 s; navazuje po přerušení
cd "$(dirname "$0")/.."; mkdir -p data/listy
tail -n +2 losovani.csv | while IFS=, read id o den k v; do
  f=data/listy/$(basename "$k"); [ -z "$k" ] && continue
  [ -f "$f" ] && [ "$(stat -f %z "$f")" = "$v" ] && continue
  curl -s -m 200 --retry 3 -o "$f" "https://library.oarcloud.noaa.gov/$k" || echo "chyba $id"; sleep 1
done
ls data/listy | wc -l
