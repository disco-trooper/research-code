"""Seznam osob z abecedního rejstříku BBLD (jen číslo a roky, bez jmen) a náhodné pořadí."""
import csv, random, re, string
from web import DATA, stahni

RADEK = re.compile(r'<li><a href="/([0-9A-Z-]+)" title=[^>]*>(.*?)</a>')
ROKY = re.compile(r"\((\d{4})-(\d{4})\)\s*$")
osoby = {}
vse = 0
for p in string.ascii_lowercase:
    html = stahni(f"https://bbld.de/{p}", "rejstrik") or ""
    m = re.search(r"Seite 1 von (\d+)", html)
    for s in range(1, int(m[1]) + 1 if m else 1):
        if s > 1:
            html = stahni(f"https://bbld.de/{p}?page={s}", "rejstrik") or ""
        for cislo, popis in RADEK.findall(html):
            vse += 1
            r = ROKY.search(popis)
            if r and 1700 <= int(r[1]) <= 1917:
                osoby[cislo] = (int(r[1]), int(r[2]))
poradi = sorted(osoby)
random.Random(20261224).shuffle(poradi)
with open(DATA / "seznam.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["poradi", "bbld", "narozen", "zemrel"])
    w.writerows([i, c, *osoby[c]] for i, c in enumerate(poradi, 1))
gnd = sum(c.startswith("GND") for c in osoby)
print(f"záznamů {vse}, osob 1700–1917 zemřelých {len(osoby)}, z toho číslo ve tvaru GND {gnd}")
