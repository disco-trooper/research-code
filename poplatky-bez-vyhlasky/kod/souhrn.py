"""Čísla do ZKOUSKA.md z ručního čtení (data/rucne.json). Pravidla R1 až R3 z PLAN.md.

nice -n 15 uv run --no-project poplatky-obci/kod/souhrn.py
"""
import json
from math import comb
from pathlib import Path

r = json.load(open(Path(__file__).parent.parent / "data" / "rucne.json"))


def meze(k, n):
    """Clopper–Pearson 95 %, půlením."""
    def f(p, a, b):
        return sum(comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(a, b))

    def pul(podm):
        lo, hi = 0.0, 1.0
        for _ in range(60):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if podm(m) else (lo, m)
        return lo
    return (0.0 if k == 0 else pul(lambda p: f(p, k, n + 1) < 0.025), 1.0 if k == n else pul(lambda p: f(p, 0, k + 1) > 0.025))


def tisk(popis, k, n):
    a, b = meze(k, n)
    print(f"{popis}: {k} z {n} ({k / n:.0%}; {a:.0%} až {b:.0%})")


zivy = len(r["zivy web"]["dolozeno nebo vyvraceno"])
tisk("rozhodnuto na živém webu", zivy, 30)
tisk("rozhodnuto i s archivem", zivy + len(r["archiv navic"]), 30)
tisk("web zakázán nebo chybí", len(r["zakaz"]), 30)
tisk("vyhledávač dal jinou obec", len(r["prvni nalezeny web patril jine obci stejneho jmena"]), 30)
tisk("kandidát vyhlášku měl", len(r["kandidat mel podle Sbirky vyhlasku ucinnou 1. 1. 2025"]), 30)
omyly = len(r["kontrola: mylne chybi"])
tisk("kód mylně hlásí chybějící vyhlášku", omyly, 20)
print("R1", "KONEC" if zivy <= 9 else "dál", "| R2", "KONEC" if omyly >= 3 else "dál", "| R3", "KONEC" if len(r["zakaz"]) >= 12 else "dál")
