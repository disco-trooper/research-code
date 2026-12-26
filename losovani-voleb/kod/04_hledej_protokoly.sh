#!/bin/bash
# Spouštět přes `source` v prostředí s mcp-tinyfish (limit 30 dotazů/min). Uloží surové výsledky; hotové přeskočí.
D=data/hledani
hled(){ [ -s "$D/$1.json" ] && return; for p in 1 2 3 4; do mcp-tinyfish search "$2" --location CZ --language cs ${3:+--include-domains "$3"} > "$D/$1.tmp" 2>&1; sleep 2.6; grep -q '"results"' "$D/$1.tmp" && { mv "$D/$1.tmp" "$D/$1.json"; return; }; sleep 14; done; echo "selhalo $1"; }
while IFS=$'\t' read -r n d m; do
 for r in 2026 2022; do
  hled "${n}_${r}_a" "$m volby do zastupitelstva $r protokol o losování pořadí volebních stran na hlasovacím lístku"
  hled "${n}_${r}_b" "losování čísel volebních stran volby do zastupitelstva $r registrace kandidátních listin" "$d"
 done
done < data/domeny.tsv
# 2. kolo: data podání a rok 2022
while IFS=$'\t' read -r n d m; do
  hled "${n}_2026_c" "$m seznam podaných kandidátních listin volby do zastupitelstva 2026 kandidátní listina podána dne rozhodnutí o registraci" "$d"
  hled "${n}_2022_c" "$m záznam o losování vylosovaná čísla volebních stran komunální volby 2022 registrace kandidátních listin"
done < data/domeny.tsv
