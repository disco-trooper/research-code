"""Losuje dvojice dnů pro ostrý běh do losovani.csv. V každém měsíci náhodné pořadí všech přípustných dnů: hlavní, záloha, náhradníci."""
import csv, datetime as dt, random
from pathlib import Path
r = random.Random(20261225); K = Path(__file__).resolve().parent.parent
SVATKY = {dt.date(1862, 4, 18), dt.date(1863, 4, 3), dt.date(1864, 3, 25), dt.date(1865, 4, 14)} | {dt.date(y, 12, 25) for y in range(1862, 1865)}
mes = [(y, m) for y in range(1862, 1866) for m in range(1, 13) if (y, m) <= (1865, 4)]; J = dt.timedelta(1)
h8, z4 = set(r.sample(mes, 300 - 7 * len(mes))), set(r.sample(mes, 150 - 3 * len(mes)))
with (K / "losovani.csv").open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["mesic", "poradi", "datum", "skupina"])
    for y, m in mes:
        d = dt.date(y, m, 1); D = []
        while d.month == m:
            if d.weekday() < 5 and d not in SVATKY and d + J not in SVATKY and d + J <= dt.date(1865, 4, 30): D.append(d)
            d += J
        r.shuffle(D); a = 7 + ((y, m) in h8); b = a + 3 + ((y, m) in z4)
        for i, d in enumerate(D): w.writerow([f"{y}_{m:02d}", i + 1, d, "hlavni" if i < a else "zaloha" if i < b else "nahradnik"])
