#!/bin/sh
# Stáhne z NOAA jen stanice, které podle inventáře mají TMAX i TMIN aspoň 5 let v 1931-1940.
# Země: bývalý SSSR (dnešní kódy) + sousedé jako kontrola mimo SSSR. Jedno spojení, znovu použité.
set -e
cd "$(dirname "$0")/../data"
for f in ghcnd-stations.txt ghcnd-inventory.txt readme.txt; do [ -s $f ] || curl -sSfO --retry 3 https://www.ncei.noaa.gov/pub/data/ghcn/daily/$f; done
awk 'substr($1,1,2)~/^(RS|UP|KZ|UZ|TX|KG|TI|BO|MD|AM|AJ|GG|EN|LG|LH|FI|PL|RO|SW|NO|HU|EZ|LO|TU|IR|JA|CH|MG)$/ && ($4=="TMAX"||$4=="TMIN"){a=($5>1931)?$5:1931;b=($6<1940)?$6:1940;if(b-a>=4)n[$1]++} END{for(s in n)if(n[s]==2)print s}' ghcnd-inventory.txt | sort > stanice_ke_stazeni.txt
wc -l < stanice_ke_stazeni.txt
mkdir -p dly
while read s; do [ -s dly/$s.dly ] || printf 'url = "https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/%s.dly"\noutput = "dly/%s.dly"\n' $s $s; done < stanice_ke_stazeni.txt > /tmp/sk_curl.cfg
[ -s /tmp/sk_curl.cfg ] && curl -sS -f --retry 3 -K /tmp/sk_curl.cfg || true
ls dly | wc -l
# Hodinová hlášení ISD pro kontrolu přiřazení dnů (stanice v data/isd_stanice.txt)
mkdir -p isd
[ -s isd_stanice.txt ] && while read w s; do for y in 1933 1934 1936 1937; do [ -s isd/$w-$y.gz ] || printf 'url = "https://www.ncei.noaa.gov/pub/data/noaa/%s/%s0-99999-%s.gz"\noutput = "isd/%s-%s.gz"\n' $y $w $y $w $y; done; done < isd_stanice.txt > /tmp/sk_isd.cfg
[ -s /tmp/sk_isd.cfg ] && curl -sS -f --retry 3 -K /tmp/sk_isd.cfg || true
ls isd | wc -l
