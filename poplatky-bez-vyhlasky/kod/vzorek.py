"""Rámec kandidátů a losování. Jména a IČO jdou jen do data/ (mimo git).

nice -n 15 uv run poplatky-obci/kod/vzorek.py
"""
import json
import random
import zipfile
from collections import defaultdict
from pathlib import Path

D = Path(__file__).parent.parent / "data"
POLOZKY = {"1341": "psi", "1345": "odpad", "1346": "odpad"}  # 1346 jen kvůli shodě s výběrem oponenta


def cislo(s):
    s = s.strip()
    return -float(s[:-1]) if s.endswith("-") else float(s)


def prijmy(soubor, polozky):
    r = defaultdict(float)
    with zipfile.ZipFile(D / soubor) as z:
        jmeno = next(n for n in z.namelist() if n.startswith("FINM201"))
        with z.open(jmeno) as f:
            for radek in f:
                p = radek.decode("cp1250", "replace").split(";")
                if len(p) > 12 and p[9] in polozky:
                    r[p[4].strip(), POLOZKY[p[9]], p[5] == "CZ010"] += cislo(p[12])
    return r


vyhl = {}
for t, f in (("psi", "psi.json"), ("odpad", "odpad.json")):
    vyhl[t] = {m["ico"].zfill(8): m for m in json.load(open(D / f))["municipalities"]}
ovm = json.load(open(D / "ovm.jsonld"))["položky"]
obce = {}
for o in ovm:
    if any(k["kategorie"].endswith("/KO14") for k in o.get("seznam-kategorií", [])) and o.get("datové-schránky") and o.get("ičo"):
        n = o["název"]
        obce[o["ičo"]] = {"nazev": n["cs"] if isinstance(n, dict) else n, "ds": o["datové-schránky"][0]["identifikátor-ds"]}
print("obcí v registru OVM:", len(obce))

# deset obcí oponenta: stejný výpočet a stejné semínko jako v jeho protokolu
a = {(i, t): v for (i, t, _), v in prijmy("finm2025.zip", POLOZKY).items()}
b = {(i, t): v for (i, t, _), v in prijmy("finm2023.zip", POLOZKY).items()}
s = {t: [(i, v, b.get((i, t), 0.0)) for (i, x), v in a.items() if x == t and v > 0 and i not in vyhl[t] and v >= 0.5 * b.get((i, t), 0) > 0] for t in vyhl}
random.seed(20261225)
oponent = {x[0] for t in ("psi", "odpad") for x in random.sample(sorted(s[t]), 5)}
print("oponent: síto", {t: len(v) for t, v in s.items()}, "vylosováno", len(oponent))

prij = prijmy("finm2025.zip", ("1341", "1345"))
kand, maji = {}, {}
for t in ("psi", "odpad"):
    x = {i for (i, u, praha), v in prij.items() if u == t and v > 0 and not praha}
    print(t, "jednotek s příjmem mimo Prahu", len(x), "z toho obcí", len(x & obce.keys()))
    x &= obce.keys()
    kand[t] = sorted(x - vyhl[t].keys() - oponent)
    maji[t] = sorted((x & vyhl[t].keys()) - oponent)
    print("  kandidátů bez oponentových", len(kand[t]), "| se záznamem vyhlášky", len(maji[t]))
    pozdni = [i for i in maji[t] if min((o.get("effectiveFrom") or "9999") for o in vyhl[t][i]["ordinances"]) > "2025-01-01"]
    print("  z nich nejstarší dnešní vyhláška účinná až po 1. 1. 2025:", len(pozdni))

rng = random.Random("poplatky-obci-2025")
vyber, pouzite = [], set()
for skupina, zdroj, pocty in (("kandidat", kand, (20, 10)), ("ma", maji, (10, 10))):
    for t, n in zip(("psi", "odpad"), pocty):
        for i in rng.sample([i for i in zdroj[t] if i not in pouzite], n):
            pouzite.add(i)
            vyber.append({"k": f"{skupina[0].upper()}{len(vyber) + 1:02d}", "skupina": skupina, "poplatek": t, "ico": i, **obce[i]})
json.dump(vyber, open(D / "vyber.json", "w"), ensure_ascii=False, indent=1)
print("vylosováno", len(vyber))
