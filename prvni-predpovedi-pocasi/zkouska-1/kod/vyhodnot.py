"""Shoda přepisů a pravidla P1–P7. Úspěšnost předpovědí nepočítá: předpověď a skutečnost nikdy nespojí.
  vyhodnot.py            souhrn do vysledky/prepisy-souhrn.json
  vyhodnot.py --vzorek   vylosuje 60 shodných polí pro rozhodčího (vypíše jen místo, ne text)"""
import json, random, re, statistics as S, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from vitr import KRAJE, bod, kraj, sloupec, vysec
K = Path(__file__).resolve().parent.parent; D = K / "data"; klic = json.loads((D / "klic.json").read_text())
BRIT = {s for v in KRAJE.values() for s in v}
nac = lambda k, f: json.loads((D / "prepisy" / k / f"{f}.json").read_text())
# sloupce s předpovědí; u starších listů je levý sloupec zpětný popis („since last report“)
PRAVY = {"1861_09_23", "1861_10_09", "1861_10_20", "1862_06_23"}; JEDEN = {"1861_09_11"}

def st(n):
    s = re.sub(r"[^a-z]", "", n.lower())
    return next((b for b in BRIT if s.startswith(b[:6])), None)

def predp(k, f, podobne=False, **kw):
    j = nac(k, f); l = klic[f]; out = {}; sl = ["left"] if l in JEDEN else ["right"] if l in PRAVY else ["left", "right"]
    rad = [r for r in j["rows"] if kraj(r["district"])]
    for s in sl:
        tx = sloupec([r[s] or "" for r in j["rows"]], podobne); kk = [kraj(r["district"]) for r in j["rows"]]
        for q, t in zip(kk, tx):
            if q: out[f, q, s] = (vysec(t, **kw), t)
    return out

def mer(k, f):
    return {(f, st(r["station"])): r for r in nac(k, f)["rows"] if st(r["station"])}

P = sorted(f for f in klic if f[0] == "p"); M = sorted(f for f in klic if f[0] == "m")
pA, pB = ({a: b for f in P for a, b in predp(k, f).items()} for k in "AB"); mA, mB = ({a: b for f in M for a, b in mer(k, f).items()} for k in "AB")
norm = lambda r, c: bod(r[c]) if bod(r[c]) is not None else re.sub(r"[^A-Z?]", "", r[c].upper())
polep = sorted(set(pA) | set(pB)); polem = sorted(set(mA) | set(mB))
shp = {q: q in pA and q in pB and pA[q][0] == pB[q][0] for q in polep}
def shm(c, pole): return {q: q in mA and q in mB and norm(mA[q], c) == norm(mB[q], c) for q in pole}
smer = [q for q in polem if any(q in m and norm(m[q], "dir") not in ("",) for m in (mA, mB))]
sm = shm("dir", smer)

if "--vzorek" in sys.argv:
    r = random.Random(60); a = sorted(r.sample([q for q in polep if shp[q]], 30)); b = sorted(r.sample([q for q in smer if sm[q]], 30))
    (D / "vzorek.json").write_text(json.dumps([a, b])); print(*a, *b, sep="\n"); sys.exit()

ok = lambda k, X: sum(v[0][0] is not None for v in X.values()) / len(X)
w = [v[0][0][1] for v in pA.values() if v[0][0]]
dny = {}
for (f, s), r in mA.items():
    for q, v in KRAJE.items():
        if s in v and q not in ("jih", "zapad"): dny.setdefault((f, q), []).append(bod(r["dir"]) is not None and r["force"].strip() != "0")
xs = [q for q in polem if any(q in m and norm(m[q], "xdir") for m in (mA, mB))]
duv = lambda X: {d: sum(v[0][1] == d for v in X.values()) for d in {v[0][1] for v in X.values() if v[0][1]}}
fs = [q for q in polem if any(q in m and m[q]["force"].strip() for m in (mA, mB))]
v = {"poli_predpovedi": len(polep), "P2_shoda_vysece": sum(shp.values()) / len(polep),
 "P2_jen_kde_oba_pouzitelne": [sum(shp[q] for q in z) / len(z) for z in [[q for q in polep if q in pA and q in pB and pA[q][0][0] and pB[q][0][0]]]][0],
 "P2_shoda_po_listech": {klic[f]: f"{sum(shp[q] for q in polep if q[0] == f)}/{sum(q[0] == f for q in polep)}" for f in P},
 "P2_leva_prava": {s: [sum(shp[q] for q in polep if q[2] == s), sum(q[2] == s for q in polep)] for s in ("left", "right")},
 "P3_poli": len(smer), "P3_shoda_ranni_smer": sum(sm.values()) / len(smer), "shoda_ranni_sila": sum(shm("force", fs).values()) / len(fs),
 "smer_nejvetsi_sily": [len({q[0] for q in xs}), len(xs), sum(shm("xdir", xs).values()) / len(xs)],
 "P5_pouzitelnych": {"A": ok("A", pA), "B": ok("B", pB)}, "duvody": {"A": duv(pA), "B": duv(pB)},
 "P5_se_similar_jako_odkaz": {k: ok(k, {a: b for f in P for a, b in predp(k, f, True).items()}) for k in "AB"},
 "P6_median_sirky": S.median(w), "sirky": {x: w.count(x) for x in sorted(set(w))},
 "P7_kraju_se_dvema": sum(sum(x) >= 2 for x in dny.values()) / len(dny), "P7_listu_kraju": len(dny), "stanic_na_kraj": S.mean(sum(x) for x in dny.values()),
 "cas_prepisu_s": {k: S.mean(nac(k, f)["_s"] for f in P + M) for k in "AB"}}
v["vstup_umela"] = dict(sirky=w, pouzitelnost=ok("A", pA), chybi=1 - sum(sum(x) for x in dny.values()) / sum(len(x) for x in dny.values()))
(K / "vysledky" / "prepisy-souhrn.json").write_text(json.dumps(v, ensure_ascii=False, indent=1)); print(json.dumps(v, ensure_ascii=False, indent=1))
if (D / "rozhodci-p.json").exists():          # P4: rozhodčí proti shodným polím
    rp, rm = (json.loads((D / f"rozhodci-{x}.json").read_text()) for x in "pm"); ch = []
    for q, t in rp.items():
        if pA[tuple(q.split("|"))][0][0] != vysec(t)[0]: ch.append((q, t, pA[tuple(q.split("|"))]))
    for q, t in rm.items():
        if norm(mA[tuple(q.split("|"))], "dir") != bod(t): ch.append((q, t, mA[tuple(q.split("|"))]["dir"]))
    v["P4_chyb"] = [len(ch), len(rp) + len(rm)]; print("P4", v["P4_chyb"], ch)
    (K / "vysledky" / "prepisy-souhrn.json").write_text(json.dumps(v, ensure_ascii=False, indent=1))
if "--neshody" in sys.argv:
    for q in polep:
        if not shp[q]: print(klic[q[0]], *q, "| A:", pA.get(q), "| B:", pB.get(q))
    for q in smer:
        if not sm[q]: print(klic[q[0]], q, mA.get(q, {}).get("dir"), mB.get(q, {}).get("dir"))
if all((D / "prepisy" / "C" / f"{f}.json").exists() for f in klic):      # dodatek po výsledku, verdikt nemění
    pC = {a: b for f in P for a, b in predp("C", f).items()}; mC = {a: b for f in M for a, b in mer("C", f).items()}; dod = {}
    for jm, (p1, m1), (p2, m2) in (("A-C", (pA, mA), (pC, mC)), ("B-C", (pB, mB), (pC, mC))):
        q = sorted(set(p1) | set(p2)); s = [x for x in sorted(set(m1) | set(m2)) if any(x in m and norm(m[x], "dir") for m in (m1, m2))]
        dod[jm] = dict(vysec=sum(x in p1 and x in p2 and p1[x][0] == p2[x][0] for x in q) / len(q), smer=sum(x in m1 and x in m2 and norm(m1[x], "dir") == norm(m2[x], "dir") for x in s) / len(s), poli=[len(q), len(s)])
    v["dodatek_C"] = dod; print("dodatek", dod); (K / "vysledky" / "prepisy-souhrn.json").write_text(json.dumps(v, ensure_ascii=False, indent=1))
