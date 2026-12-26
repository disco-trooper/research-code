"""Vypíše z uložených stránek místa, kde se poplatek potkává s rokem, k ručnímu čtení.

uv run --no-project poplatky-obci/kod/doklady.py K01 K02 …
"""
import json
import re
import sys
from pathlib import Path

D = Path(__file__).parent.parent / "data"
SLOVA = {"psi": r"ze ps[ůa]|za psa|\bps[ůiy]\b|\bpsa\b|psů", "odpad": r"odpad|popeln|svoz"}
vyber = {o["k"]: o for o in json.load(open(D / "vyber.json"))}
for k in sys.argv[1:]:
    t = vyber[k]["poplatek"]
    print(f"\n######## {k} {t}")
    videno = set()
    for f in sorted((D / "weby" / k).glob("*.txt")):
        url, _, tx = f.read_text().partition("\n")
        tx = re.sub(r"\s+", " ", tx)
        kusy = []
        for m in re.finditer(SLOVA[t], tx, re.I):
            u = tx[max(0, m.start() - 160): m.end() + 200]
            if re.search(r"poplat|sazb|splatn|úhrad|platb|Kč|smlouv", u, re.I) and re.search(r"202[3-7]|Kč", u):
                if not kusy or m.start() > kusy[-1][0] + 300:
                    kusy.append((m.start(), u))
        kusy = [u for _, u in kusy if u not in videno][:4]
        videno.update(kusy)
        if kusy:
            print(f"-- {f.name} {url}")
            for u in kusy:
                print("   •", u)
