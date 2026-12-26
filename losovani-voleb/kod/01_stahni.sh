#!/bin/bash
# Stáhne registry a číselníky ČSÚ do data/csu (znovu spustitelné).
set -e; cd "$(dirname "$0")/.."; mkdir -p data/csu; cd data/csu
B=https://www.volby.cz/opendata
for u in kv2006/KV2006_reg_20230224_csv.zip kv2006/KV2006_cisel_20230224_csv.zip kv2010/KV2010_reg_20230224_csv.zip kv2010/KV2010_cisel_20230224_csv.zip kv2014/KV2014_reg_20230224_csv.zip kv2014/KV2014_cisel_20230224_csv.zip kv2018/KV2018_reg_20230224_csv.zip kv2018/KV2018_cisel_20230224_csv.zip kv2022/KV2022reg20260328_csv.zip kv2022/KV2022ciselniky20260328_csv.zip kv2026/KV2026reg20261011_csv.zip kv2026/KV2026ciselniky20261011_csv.zip; do
 f=$(basename $u); d=$(dirname $u)_$(echo $f | grep -q reg && echo reg || echo cis)
 [ -d $d ] && continue; curl -fsSL -o $f $B/$u; mkdir -p $d; unzip -qo $f -d $d; sleep 1
done
for y in 2006 2010 2014 2018 2022 2026; do curl -fsSL -o popis$y.htm $B/kv$y/KV${y}regPopis.htm; done
