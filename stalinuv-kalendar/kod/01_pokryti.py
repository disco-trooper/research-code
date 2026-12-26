"""Krok 1a: pokrytí stanic. Počítá jen počty platných dnů, žádné teploty ani rozdíly."""
import csv
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from spolecne import *


def jedna(sid):
    x, n, fl = nacti(sid)
    ok = np.isfinite(x) & np.isfinite(n)
    leta = [ok[[i for i, d in enumerate(DNY) if d.year == y]].mean() for y in range(1932, 1940)]
    return sid, ok.mean(), sum(v >= .8 for v in leta), fl


if __name__ == "__main__":
    st = stanice()
    ids = [l.strip() for l in open(DATA / "stanice_ke_stazeni.txt")]
    with ProcessPoolExecutor(4) as ex:
        r = list(ex.map(jedna, ids, chunksize=8))
    with open(DATA / "pokryti.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("id lat lon jmeno podil_dnu roku_nad_80 vadnych_hodnot".split())
        for sid, p, l, fl in r:
            w.writerow([sid, *st[sid], f"{p:.4f}", l, fl])
    print("staženo", len(r), "| >=80 % celého období:", sum(x[1] >= .8 for x in r), "| >=5 let po >=80 %:", sum(x[2] >= 5 for x in r))
