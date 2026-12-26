"""Zkouška se zakrytým výsledkem. Nové a staré datum GND se nikdy nerozlišují: vypisuje se jen jejich součet."""
import csv, importlib, json, random, sys
from collections import Counter
from bbld import narozeni
from datumy import eeva_dvojice, na_novy, rozdil, skupina
from gnd import nacti
from jadro import falesne_posuny
from web import DATA, KOREN, stahni

stahovani = importlib.import_module("04_stahni_zkousku")
hlavni, cizina, eeva = stahovani.seznamy()


def bbld(g):
    html = stahni(f"https://bbld.de/GND{g}", "bbld")
    return narozeni(html) if html else {"druh": "stránka chybí", "stare": None, "nove": None, "datum": None, "text": ""}


def zakryte(dvojice):
    """dvojice: (záznam GND, staré datum). Vrací jen součty, které nic neprozradí o poměru nové : staré."""
    c = Counter()
    for z, stare in dvojice:
        if not z:
            c["GND chybí"] += 1
            continue
        s = skupina(z)
        c["skupina " + s] += 1
        if s == "tiché":
            d, nove = z["data"][0], na_novy(stare)
            c["jedno z obou" if d in (stare, nove) else "jiné"] += 1
            c["falešný posun"] += rozdil(nove, d) in falesne_posuny(stare)
    return dict(c)


B = {g: bbld(g) for g in hlavni}
Z = nacti(hlavni + cizina + [g for _, g in eeva])
G = {g: Z.get(g) for g in hlavni}
v = {"P1 druh data v BBLD (300)": Counter(b["druh"] for b in B.values()),
     "P1 druh data v BBLD (prvních 200)": Counter(B[g]["druh"] for g in hlavni[:200]),
     "P2 GND nalezeno": f"{sum(z is not None for z in G.values())} z {len(G)}",
     "GND skupiny (300)": Counter(skupina(z) for z in G.values() if z),
     "P1/P8/P10 hlavní skupina": zakryte([(G[g], b["stare"]) for g, b in B.items()
                                          if b["stare"] and (not b["nove"] or na_novy(b["stare"]) == b["nove"])])}

v["P4 dvojice v BBLD podle století"] = Counter(
    "sedí" if na_novy(b["stare"]) == b["nove"] else f"nesedí ({rozdil(b['nove'], b['stare'])} dnů)"
    for b in map(bbld, {*hlavni, *cizina, *(g for _, g in eeva)}) if b["nove"] and b["stare"])

# P5 a kontrola EEVA: BBLD proti EEVA, bez GND
spor, posuny, dvojice = Counter(), Counter(), []
for e, g in eeva:
    html = stahni(stahovani.EEVA.format(e), "eeva")
    par = eeva_dvojice(html) if html else None
    if not par:
        spor["EEVA bez dvojice"] += 1
        continue
    nove, stare = par
    if not 1700 <= stare[0] <= 1917:
        continue
    posuny["sedí" if na_novy(stare) == nove else f"nesedí ({rozdil(nove, stare)} dnů)"] += 1
    if na_novy(stare) == nove:
        dvojice.append((Z.get(g), stare))
    b = bbld(g)
    d = b["datum"]
    if b["stare"]:
        spor["BBLD označené, " + ("souhlasí" if b["stare"] == stare else "nesouhlasí")] += 1
    elif not d:
        spor["BBLD bez jednoho neoznačeného data"] += 1
    elif d in (nove, stare):
        spor["BBLD = nové" if d == nove else "BBLD = staré"] += 1
    else:
        spor["liší se o 10–13 dnů" if 10 <= abs(rozdil(d, nove)) <= 13 else "jiný rozdíl"] += 1
v["EEVA posun podle století"] = posuny
v["P5 neoznačené datum BBLD proti EEVA"] = spor
v["mimo plán: EEVA jako pravda, zakryto"] = zakryte(dvojice)
# P9: cizina, není součástí hlavní skupiny
c = Counter()
for g in cizina:
    d, z = bbld(g)["datum"], Z.get(g)
    if d and z and len(z["data"]) == 1:
        r = abs(rozdil(d, z["data"][0]))
        c["stejné" if r == 0 else "o 11–13 dnů" if 11 <= r <= 13 else "jiný rozdíl"] += 1
v["P9 cizina"] = c

(KOREN / "vysledky" / "zkouska.json").write_text(json.dumps(v, ensure_ascii=False, indent=1) + "\n")
print(json.dumps(v, ensure_ascii=False, indent=1))

if "--rucne" in sys.argv:  # podklady k ručnímu čtení, zůstávají v data/
    with open(DATA / "rucne_bbld.txt", "w") as f:
        for g in random.Random(3).sample(hlavni, 40):
            f.write(f"{B[g]['druh']:12} {B[g]['stare'] or ''} | {B[g]['text']}\n")
    with open(DATA / "rucne_poznamky.txt", "w") as f:
        for z in [*G.values(), *(Z.get(g) for _, g in eeva), *(Z.get(g) for g in cizina)]:
            if z and z["data"]:
                zakryj = lambda t: "".join("#" if x.isdigit() else x for x in t)
                f.write(f"{skupina(z):9} | " + " || ".join(map(zakryj, z["poznamky"])) + " ## " + " || ".join(map(zakryj, z["zdroje"])) + "\n")
