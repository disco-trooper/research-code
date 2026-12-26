#!/bin/bash
# třetí čtení: balíčky T### třemi čtenáři Claude Opus 5.6, každý v novém sezení. Zastavit: touch data/ctenari/STOP
D="$(cd "$(dirname "$0")/.." && pwd)"; P=$D/data/plny; W=${W:-$D/data/ctenari}; mkdir -p $W; cd $W || exit 1; export UV_CACHE_DIR=/tmp/uv-cache
radku(){ cat "$P/cteni3/$1.tsv" 2>/dev/null | wc -l | tr -d ' '; }
ctenar(){ d=$1; omp --model anthropic/claude-opus-5-6 --thinking medium --no-session --mode json -p "Přečti $D/POKYN-CTENAR-3.md a řiď se jím, balíček $d. Čti obrázky sám nástrojem na čtení souborů. Nic jiného neotvírej a nic necommituj." > $d.json 2> $d.err; n=$(radku $d); echo "$(date +%T) $d řádků $n z $(wc -l < $P/balicky/$d.tsv | tr -d ' ')"
  grep -qiE 'usage limit|rate.?limit|limit reached' $d.err && touch LIMIT; jq -c 'select(.type=="tool_execution_start")|[.toolName,(.args|tostring|.[0:300])]' $d.json >> $d.kroky; rm -f $d.json; }
while :; do
  [ -e STOP ] && { echo STOP; break; }; [ -e LIMIT ] && { echo "limit, pauza 30 min"; sleep ${PAUZA:-1800}; rm -f LIMIT; }
  L=""; for f in $P/balicky/T*.tsv; do b=$(basename $f .tsv); [ $(radku $b) -lt $(wc -l < $f) ] && L="$L $b"; done
  [ -z "$L" ] && { (cd $D && uv run --with rapidfuzz --with numpy --with pillow python kod/stav.py treti | cut -c1-300); echo TRETI_PRECTENO; break; }
  pred=$(cat $P/cteni3/*.tsv 2>/dev/null | wc -l); set -- $L; for i in 1 2 3; do [ -n "${!i}" ] && ctenar ${!i} & done; wait; [ $(cat $P/cteni3/*.tsv 2>/dev/null | wc -l) -le $pred ] && touch LIMIT
done
