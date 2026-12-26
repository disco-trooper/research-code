"""OSTRÝ BĚH. Bez souboru narozeniny-12-dni/SCHVALENO (vytváří majitel) skončí dřív, než cokoli načte."""
import json, pathlib, sys

KOREN = pathlib.Path(__file__).resolve().parent.parent
if not (KOREN / "SCHVALENO").is_file():
    sys.exit("Ostrý běh není schválen: chybí soubor SCHVALENO.")
VYSTUP = KOREN / "vysledky" / "hlavni.json"
if VYSTUP.exists():
    sys.exit("Hlavní výsledek už existuje, podruhé se nepočítá.")

import csv
from collections import Counter
from bbld import narozeni
from datumy import na_novy
from gnd import nacti
from jadro import spocti
from web import DATA, stahni

with open(DATA / "seznam.csv") as f:
    cisla = [r["bbld"] for r in csv.DictReader(f) if r["bbld"].startswith("GND")]
vybrane, vyrazeno = {}, Counter()
for c in cisla:
    html = stahni(f"https://bbld.de/{c}", "bbld")
    b = narozeni(html) if html else {"druh": "stránka chybí", "stare": None}
    if not b["stare"]:
        vyrazeno[b["druh"]] += 1
    elif b["nove"] and na_novy(b["stare"]) != b["nove"]:
        vyrazeno["posun nesedí"] += 1
    elif not 1700 <= b["stare"][0] <= 1917:
        vyrazeno["rok mimo období"] += 1
    else:
        vybrane[c[3:]] = b["stare"]
zaznamy = nacti(list(vybrane))
vyrazeno["GND chybí"] = len(vybrane) - len(zaznamy)
osoby = [(zaznamy[g], stare) for g, stare in vybrane.items() if g in zaznamy]
VYSTUP.write_text(json.dumps(spocti(osoby) | {"vyrazeno": vyrazeno}, ensure_ascii=False, indent=1))
print(VYSTUP.read_text())
