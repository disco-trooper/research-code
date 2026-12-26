#!/bin/bash
# Spouštět přes `source` (mcp-tinyfish, 30 dotazů/min). Dva dotazy na osobu: rok voleb a předchozí období.
D=data/hledani_starostu; mkdir -p $D
jq -r '.[]|[.n,.rok,.NAZEVZAST,.JMENO,.PRIJMENI]|@tsv' data/vzorek_100_starostu.json | while IFS=$'\t' read -r n r o j p; do
 [ -s $D/$n.json ] && continue
 for t in 1 2 3; do mcp-tinyfish search "$j $p starosta $o $((r-1)) $r" --location CZ --language cs > $D/$n.tmp 2>&1; sleep 2.6; grep -q '"results"' $D/$n.tmp && { mv $D/$n.tmp $D/$n.json; break; }; sleep 15; done
done
# 2. kolo u nejistých: jen výsledky zveřejněné v uplynulém volebním období
mkdir -p data/hledani_starostu/2
jq -r '.[]|[.n,.rok,.NAZEVZAST,.JMENO,.PRIJMENI]|@tsv' data/vzorek_100_starostu.json | while IFS=$'\t' read -r n r o j p; do
 case " $(cat data/nejiste.txt) " in *" $n "*) ;; *) continue;; esac
 [ -s data/hledani_starostu/2/$n.json ] && continue
 for t in 1 2 3; do mcp-tinyfish search "starosta $j $p $o město obec" --location CZ --language cs --after-date $((r-4))-12-01 --before-date $r-10-05 > data/hledani_starostu/2/s2.tmp 2>&1; sleep 2.5; grep -q '"results"' data/hledani_starostu/2/s2.tmp && { mv data/hledani_starostu/2/s2.tmp data/hledani_starostu/2/$n.json; break; }; sleep 14; done
done
