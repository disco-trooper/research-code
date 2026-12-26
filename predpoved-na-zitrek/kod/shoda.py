"""Mez M2: shoda čtení A a B v „zítra déšť ano/ne“. Použití: shoda.py [soubor B ...]; bez argumentu vezme data/cteni2/B-*.tsv.
Pole, které přečetl jen jeden, je neshoda; pole, které nemá ani jeden, se nepočítá (hlídá ho M1)."""
import csv, sys, glob, json, pathlib, collections, random
from vysledekA import ctenia, yn, Z
def nactiB(soubory):
    B = {}
    for f in soubory:
        for r in csv.DictReader(open(f, encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE):
            k = (r["list"].strip(), r["oblast"].strip()); assert k not in B, ("dvakrát", k)
            B[k] = (None if r["stupen"].strip() in ("-", "–", "") else int(r["stupen"]), r.get("citace") or "")
    return B
def porovnej(A, B, los, mimo):
    v = []
    for i, r in los.items():
        d = r["den"].replace("-", "")
        if d in mimo or not r["soubor"]: continue
        for o in "WAS MD NJ EPA ENY WNY VA OH".split():
            a, b = A.get((d, o), (None,))[0], B.get((i, o), (None, "CHYBÍ ŘÁDEK"))
            if yn(a) is None and yn(b[0]) is None: continue
            v.append((r["obdobi"], i, d, o, a, b[0], b[1]))
    return v
def souhrn(v):
    out = {}
    for jm, f in (("celkem", lambda x: 1), ("období 1", lambda x: x[0] == "1"), ("období 2", lambda x: x[0] == "2")):
        w = [x for x in v if f(x)]; de = [x for x in w if (x[4] or 0) in (1, 2) or (x[5] or 0) in (1, 2)]
        p = lambda s, g: round(100 * sum(g(x) for x in s) / max(1, len(s)), 1)
        out[jm] = dict(poli=len(w), ano_ne=p(w, lambda x: yn(x[4]) == yn(x[5])), tri_stupne=p(w, lambda x: x[4] == x[5]), poli_s_destem=len(de), ano_ne_s_destem=p(de, lambda x: yn(x[4]) == yn(x[5])))
    pod = lambda f: sum(yn(x[4]) == yn(x[5]) for x in v if f(x)) / max(1, sum(1 for x in v if f(x)))      # bez zaokrouhlení
    out["M2 splněna"] = pod(lambda x: 1) >= .95 and min(pod(lambda x: x[0] == "1"), pod(lambda x: x[0] == "2")) >= .90
    return out
if __name__ == "__main__":
    A, S, moje, mimo = ctenia(); los = {r["id"]: r for r in csv.DictReader(open(Z / "losovani.csv"))}
    if sys.argv[1:] == ["zkus"]:                       # umělé čtení B se známým počtem chyb
        r = random.Random(1); B = {(i, o): (A[x["den"].replace("-", ""), o][0], "") for i, x in los.items() for o in "WAS MD NJ EPA ENY WNY VA OH".split() if (x["den"].replace("-", ""), o) in A}
        k = [q for q in B if los[q[0]]["den"].replace("-", "") not in mimo and yn(B[q][0]) is not None]
        for q in r.sample(k, 100): B[q] = (0 if B[q][0] else 2, "")
        v = porovnej(A, B, los, mimo); n = sum(yn(x[4]) != yn(x[5]) for x in v); print("vloženo 100 chyb, nalezeno", n, "z", len(v), souhrn(v)); assert n == 100; raise SystemExit
    v = porovnej(A, nactiB(sys.argv[1:] or sorted(glob.glob(str(Z / "data/cteni2/B-*.tsv")))), los, mimo); s = souhrn(v)
    print(json.dumps(s, ensure_ascii=False, indent=1)); json.dump(s, open(Z / "vysledky/shoda.json", "w"), ensure_ascii=False, indent=1)
    with open(Z / "data/neshody.tsv", "w") as f:
        for x in v:
            if yn(x[4]) != yn(x[5]): print(*x, sep="\t", file=f)
