"""Los listů zkoušky. Losuje se z KALENDÁŘNÍCH dnů, ne ze souborů, aby se chybějící list počítal jako nepoužitelný.
Období 1: 1. 1. 1896 – 31. 12. 1910. Období 2: 1. 8. 1926 – 31. 7. 1941. Po 150 dnech; vývojových 12 + 12 listů mimo vzorek."""
import csv, datetime as dt, random, re, pathlib
Z = pathlib.Path(__file__).resolve().parent.parent
OBD = {1: (dt.date(1896, 1, 1), dt.date(1910, 12, 31)), 2: (dt.date(1926, 8, 1), dt.date(1941, 7, 31))}

def soubory():
    s = {}
    for l in open(Z / "data/klice.txt"):
        m = re.match(r"(\S+/(\d{8})\.djvu) (\d+)$", l)
        if m: s[m[2]] = (m[1], int(m[3]))
    return s

if __name__ == "__main__":
    s, r = soubory(), random.Random(20261225)
    w = csv.writer(open(Z / "losovani.csv", "w"), lineterminator="\n")
    w.writerow(["id", "obdobi", "den", "soubor", "velikost"])
    v = csv.writer(open(Z / "losovani-vyvoj.csv", "w"), lineterminator="\n")
    v.writerow(["obdobi", "den", "soubor", "velikost"])
    radky = []
    for o, (a, b) in OBD.items():
        dny = [a + dt.timedelta(i) for i in range((b - a).days + 1)]
        print(o, "dnů", len(dny), "bez souboru", sum(d.strftime("%Y%m%d") not in s for d in dny),
              "GB", round(sum(s.get(d.strftime("%Y%m%d"), ("", 0))[1] for d in dny) / 1e9, 1))
        t = r.sample(dny, 162)
        radky += [(o, d) for d in t[:150]]
        for d in sorted(t[150:]):
            k = s.get(d.strftime("%Y%m%d"), ("", 0)); v.writerow([o, d, *k])
    r.shuffle(radky)          # pořadí čtení nesmí prozradit období
    for i, (o, d) in enumerate(radky, 1):
        k = s.get(d.strftime("%Y%m%d"), ("", 0)); w.writerow([f"L{i:03d}", o, d, *k])
