"""Pořadí listů pro ostrý běh. V každém z 360 měsíců obou období se dny zamíchají (semínko 20261226) a berou se po kolech:
kolo 1 = jeden náhodný den z každého měsíce, kolo 2 = druhý … Prvních k kol je proto vždy vyvážený náhodný vzorek a dá se rozšířit na celek.
Bez nedělí do 16. 3. 1902 (list netiskl státní předpovědi) a bez dnů, jejichž soubor v archivu chybí."""
import csv, datetime as dt, random, pathlib, collections
from losovani import OBD, soubory
Z = pathlib.Path(__file__).resolve().parent.parent
if __name__ == "__main__":
    s, r, mes = soubory(), random.Random(20261226), collections.defaultdict(list)
    for o, (a, b) in OBD.items():
        for i in range((b - a).days + 1):
            d = a + dt.timedelta(i)
            if (d.weekday() == 6 and d <= dt.date(1902, 3, 16)) or d.strftime("%Y%m%d") not in s: continue
            mes[o, d.year, d.month].append(d)
    rad = []
    for k in sorted(mes):
        r.shuffle(mes[k]); rad += [(kolo, r.random(), k[0], d) for kolo, d in enumerate(mes[k], 1)]
    rad.sort(); w = csv.writer(open(Z / "poradi.csv", "w"), lineterminator="\n"); w.writerow(["kolo", "obdobi", "den", "soubor", "velikost"])
    for kolo, _, o, d in rad: w.writerow([kolo, o, d, *s[d.strftime("%Y%m%d")]])
    print(len(rad), "listů", collections.Counter(x[2] for x in rad), "GB", sum(s[x[3].strftime("%Y%m%d")][1] for x in rad) / 1e9)
