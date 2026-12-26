"""Vyhodnocení druhého pokusu. Kroky (každý navazuje na soubory předchozího):
  spory    vypíše neshody A a B do data/v2/spory.json
  vzorek   vylosuje 60 shodných polí a řekne, které výřezy má číst rozhodčí
  sporP4   pole, kde rozhodčí čte jinak než shodné A a B -> data/v2/spory-p4.json
  souhrn   pravidla P1–P7 -> vysledky/zkouska2.json
Předpověď a skutečnost se nikdy nespojí."""
import json, random, statistics as S, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from shoda import mereni, nacti, norm, porovnej, predpoved
from vitr import KRAJE, ZAKLAD, bod, kraj
K = Path(__file__).resolve().parent.parent; D = K / "data" / "v2"; klic = json.loads((D / "klic.json").read_text())
fs = sorted(klic); a, b = (nacti(D / k, fs) for k in "AB"); p, m = porovnej(a, b)
psat = lambda j, x: (D / j).write_text(json.dumps(x, ensure_ascii=False, indent=1))
cist = lambda j: json.loads((D / j).read_text())


def jmeno(q):
    """Název kraje, jak je vytištěný na listu."""
    for k in "AB":
        for r in json.loads((D / k / f"{q[0]}.json").read_text())["rows"]:
            if kraj(r["district"]) == q[1]: return r["district"]


def spor(q, x, y): return dict(id="|".join(q), vyrez=q[0], var=[x, y], misto=f"{jmeno(q)}, {q[2]} column" if q[0][0] == "p" else f"wind direction at 8 a.m. (not the extreme), station {q[1]}")


pt = lambda s, q: s[0][q][1] if q in s[0] else "(nothing written)"
mt = lambda s, q: str(s[1][q]["dir"]) if q in s[1] else "(nothing written)"
krok = sys.argv[1]
if krok == "spory":
    s = [spor(q, pt(a, q), pt(b, q)) for q in p if not p[q]] + [spor(q, mt(a, q), mt(b, q)) for q in m if not m[q]]; psat("spory.json", s); print(len(s), "sporných míst")
elif krok == "vzorek":
    r = random.Random(20261225); v = sorted(r.sample([q for q in p if p[q]], 30)) + sorted(r.sample([q for q in m if m[q]], 30)); psat("vzorek.json", v); print(",".join(sorted({q[0] for q in v})))
elif krok == "sporP4":
    s = []
    for q in map(tuple, cist("vzorek.json")):
        if q[0][0] == "p":
            r = predpoved(D / "R", q[0])
            if q not in r or r[q][0] != a[0][q][0]: s.append(spor(q, pt(a, q), r[q][1] if q in r else "(nothing written)"))
        else:
            r = mereni(D / "R", q[0])
            if q not in r or norm(r[q], "dir") != norm(a[1][q], "dir"): s.append(spor(q, mt(a, q), str(r[q]["dir"]) if q in r else "(nothing written)"))
    psat("spory-p4.json", s); print(len(s), "z 60 polí čte rozhodčí jinak")
else:
    def pul(x): return [sum(x.values()), len(x), round(sum(x.values()) / len(x), 4)]
    J = ["soudce-F", "soudce-G"]; ro, r4 = ([cist(f"{j}{x}.json") for j in J] for x in ("", "-p4")); sp, s4 = cist("spory.json"), cist("spory-p4.json")
    ozn = {s["id"]: [r[s["id"]]["volba"] for r in ro] for s in sp}
    shodni = {i: v[0] for i, v in ozn.items() if v[0] is not None and v[0] == v[1]}
    P4 = [s["id"] for s in s4 if any(r[s["id"]]["volba"] != 0 for r in r4)]
    def dva(s):
        d = {}
        for (f, st), r in s[1].items():
            for q in ZAKLAD:
                if st in KRAJE[q]: d.setdefault((f, q), []).append(bod(r["dir"]) is not None and str(r["force"]).strip() != "0")
        return d
    dd = dva(a), dva(b); W = [[x[0][0][1] for x in s[0].values() if x[0][0]] for s in (a, b)]
    pou = [round(sum(x[0][0] is not None for x in s[0].values()) / len(s[0]), 4) for s in (a, b)]
    zakr = [q for q in p if any(q in s[0] and s[0][q][0][1] == "nečitelné slovo ve směru" for s in (a, b))]
    cer = lambda k: [klic[f] for f in fs if f[0] == "p" and any(x and x != [] for x in json.loads((D / k / f"{f}.json").read_text()).get("red_corrections") or [])]
    v = dict(P2=pul(p), P2_po_listech={klic[f]: pul({q: o for q, o in p.items() if q[0] == f})[:2] for f in fs if f[0] == "p"},
        P2_sloupce={s: pul({q: o for q, o in p.items() if q[2] == s}) for s in ("left", "right")}, P3=pul(m), P4_chyb=[len(P4), 60, P4], P4_rozhodci_jinak=len(s4),
        P5=pou, P6=[S.median(x) for x in W], P7=[round(sum(sum(x) >= 2 for x in d.values()) / len(d), 4) for d in dd], krajodnu=len(dd[0]), stanic_na_kraj=S.mean(sum(x) for x in dd[0].values()),
        spory=len(sp), soudci_shodni=len(shodni), pro_clovek=[i for i in ozn if i not in shodni], soudci_daji_za_pravdu={"A": sum(x == 0 for x in shodni.values()), "B": sum(x == 1 for x in shodni.values())},
        soudci_podle_druhu={d: [sum(i in shodni for i in ozn if i[0] == d), sum(i[0] == d for i in ozn)] for d in "pm"}, nepouzitelne_necitelne=len(zakr), listy_s_cervenou={k: cer(k) for k in "AB"},
        cas_s={k: S.mean(json.loads((D / k / f"{f}.json").read_text())["_s"] for f in fs) for k in "AB"},
        vstup_umela=dict(sirky=W[0], pouzitelnost=min(pou), chybi=1 - sum(map(sum, dd[0].values())) / sum(map(len, dd[0].values()))))
    (K / "vysledky" / "zkouska2.json").write_text(json.dumps(v, ensure_ascii=False, indent=1)); print(json.dumps({k: x for k, x in v.items() if k != "vstup_umela"}, ensure_ascii=False, indent=1))
