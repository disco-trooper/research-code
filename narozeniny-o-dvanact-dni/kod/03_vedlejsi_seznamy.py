"""Náhodná pořadí pro F2 (narození v cizině) a pro srovnání s EEVA. Z Wikidat jen čísla, žádná data dnů."""
import csv, random, urllib.parse, urllib.request
from web import DATA, HLAVICKA

PRED = "PREFIX wd: <http://www.wikidata.org/entity/> PREFIX wdt: <http://www.wikidata.org/prop/direct/> "


def dotaz(q: str) -> list[list[str]]:
    r = urllib.request.Request("https://qlever.dev/api/wikidata", urllib.parse.urlencode({"query": PRED + q}).encode(),
                               HLAVICKA | {"Accept": "text/tab-separated-values"})
    radky = urllib.request.urlopen(r, timeout=120).read().decode().splitlines()[1:]
    return [[b.strip('"') for b in x.split("\t")] for x in radky]


def uloz(jmeno: str, radky: list) -> None:
    radky = sorted(map(list, {tuple(r) for r in radky}))
    random.Random(20261224).shuffle(radky)
    with open(DATA / jmeno, "w", newline="") as f:
        csv.writer(f).writerows(radky)
    print(jmeno, len(radky))


with open(DATA / "seznam.csv") as f:
    gnd = [r["bbld"][3:] for r in csv.DictReader(f) if r["bbld"].startswith("GND")]
# Německo, Švédsko, Dánsko, Rakousko, Švýcarsko, Nizozemsko, Spojené království, Francie, Itálie (dnešní hranice)
staty = " ".join(f"wd:{q}" for q in "Q183 Q34 Q35 Q40 Q39 Q55 Q145 Q142 Q38".split())
cisla = " ".join(f'"{g}"' for g in gnd)
uloz("cizina.csv", dotaz(f"SELECT DISTINCT ?g WHERE {{ VALUES ?g {{ {cisla} }} ?x wdt:P227 ?g ; wdt:P19/wdt:P17 ?s . VALUES ?s {{ {staty} }} }}"))
uloz("eeva.csv", dotaz("SELECT DISTINCT ?e ?g WHERE { ?x wdt:P9248 ?e ; wdt:P227 ?g ; wdt:P569 ?b ; wdt:P570 ?d FILTER(YEAR(?b)>=1700 && YEAR(?b)<=1917) }"))
