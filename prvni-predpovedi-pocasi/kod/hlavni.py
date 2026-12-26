"""Ostrý běh podle plánu 3. Vyžaduje vysledky/SCHVALENO.txt.
  hlavni.py --chyba   meze L1–L6 a jen chyba δ (rozhodnutí o záložních dnech); δ ani úspěšnost nevypíše
  hlavni.py           závěr; bez splněných mezí skončí
Vstup: data/ostra/{predpoved,skutecnost,clovek}.csv, meze.json, tlak/*.tsv"""
import argparse, csv, datetime as dt, json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import tlak
from jadro import *
from vitr import vysec
K = Path(__file__).resolve().parent.parent; O = K / "data" / "ostra"; cti = lambda p: list(csv.DictReader(p.open()))


def radky(P, den, stavy, stred_, sirka):
    X = [(dt.date.fromisoformat(r["datum"]).toordinal() - D0, r["kraj"], float(r[s]), float(r[t])) for r in P if int(r["den"]) == den and r["stav"] in stavy
         for s, t in [(stred_, sirka) if r["stav"] == "barva" else ("stred", "sirka")] if r[s] != "" and r[t] != ""]
    return tuple(np.array(x) for x in zip(*X)) if X else None


def rozbor(X, O8, cil, posun):
    m = pouzitelne(X[0], X[1], O8, cil, posun); X = tuple(x[m] for x in X); s, v = souperi(*X, O8, cil, posun)
    return X, s, v, {q: souhrn(s["fitzroy"] - s[q], X[0]) for q in ("kombinace", "setrvalost", "obvykly")}


def main():
    a = argparse.ArgumentParser(); a.add_argument("--chyba", action="store_true"); a = a.parse_args()
    if not (K / "vysledky" / "SCHVALENO.txt").exists(): sys.exit("Chybí vysledky/SCHVALENO.txt. Ostrý běh není schválen.")
    P = cti(O / "predpoved.csv"); los = {r["datum"]: r["skupina"] for r in cti(K / "losovani.csv")}; meze = json.loads((O / "meze.json").read_text())
    if ne := {r["datum"] for r in P} - set(los): sys.exit(f"nevylosované dny: {sorted(ne)[:5]}")
    zaloha = any(los[r["datum"]] == "zaloha" for r in P); O8, OX = np.full((DNI, len(STANICE)), np.nan), np.full((DNI, len(STANICE)), np.nan)
    for r in cti(O / "skutecnost.csv"):
        d, s = dt.date.fromisoformat(r["datum"]).toordinal() - D0, STANICE.index(r["stanice"])
        if 0 <= d < DNI: O8[d, s] = float(r["smer"] or "nan"); OX[d, s] = float(r["xsmer"] or "nan")
    podle = {(r["vyrez"], r["kraj"], r["sloupec"]): r for r in P}; C = [r for r in cti(O / "clovek.csv") if r["precteno"].strip()]
    chyb = [r for r in C if (vysec(r["precteno"])[0] or (None, None)) != tuple(float(podle[r["vyrez"], r["kraj"], r["sloupec"]][x]) for x in ("stred", "sirka"))]
    X, s, v, V = rozbor(radky(P, 1, {"ok"}, "", ""), O8, O8, 1); r = np.random.default_rng(3); f1, f2 = F1(*X, O8, O8, r, 2000), F2(*X, O8, r)
    M = {"L1 shoda vlevo": (meze["L1"], meze["L1"] >= .8), "L2 použitelných vlevo": (meze["L2"], meze["L2"] >= .7), "L3 chyb člověka ze 100": (len(chyb), len(C) == 100 and len(chyb) <= 5),
         "L4 ranní směr": (meze["L4_smer"], meze["L4_smer"] >= .9), "L4 dvě stanice": (meze["L4_kraje"], meze["L4_kraje"] >= .8), "L5 F1": (f1, abs(f1) <= .5), "L6 F2": (f2, f2 <= 2)}
    for q, (x, ok) in M.items(): print(f"{q}: {x:.3f} {'splněno' if ok else 'NESPLNĚNO'}")
    if not all(ok for _, ok in M.values()): sys.exit("ZASTAVIT bez závěru")
    se = V["kombinace"]["se"]; print(f"chyba δ: {se:.2f} bodu, dnů {V['kombinace']['dni']}")
    if a.chyba: return
    if se > 1.7 and not zaloha: sys.exit("Chyba nad 1,7: nejdřív přidat všech 150 záložních dnů.")
    zn = lambda t: 1 if t.endswith("lépe") else -1 if t.endswith("hůř") else 0; z = zaver(V["kombinace"]); pozn = []; var = {}
    for jm, st, si in (("původní znění", "puvodni_stred", "puvodni_sirka"), ("opravené znění", "opraveny_stred", "opravena_sirka")):
        var[jm] = rozbor(radky(P, 1, {"ok", "barva"}, st, si), O8, O8, 1)[3]["kombinace"]; var[jm]["zaver"] = zaver(var[jm])
        if zn(var[jm]["zaver"]) != zn(z): pozn.append(f"s opravenými poli ({jm}) vychází {var[jm]['zaver']}")
    dt_, ok = tlak.delta(*X, v["kombinace"], O8, tlak.smery(tlak.nacti(O / "tlak"))); T = souhrn(dt_[ok], X[0][ok]); shodne = np.sign(T["d"]) == np.sign(V["kombinace"]["d"])
    t = "potvrzeno" if T["prukazny"] and shodne else "opačný výsledek" if T["prukazny"] else "nezávisle nepotvrzeno"
    if t == "opačný výsledek": pozn.append("kontrola z tlaku vychází průkazně opačně")
    if pozn: z = "nerozhodnuto"
    if zaloha and se > 1.7: pozn.append(f"malý vzorek, zachytitelný rozdíl {2.8 * se:.1f} bodu")
    vys = dict(zaver=z, poznamky=pozn, tlakova_kontrola=t, tlak=T, meze={q: x for q, (x, _) in M.items()}, hlavni=dict(podily={q: 100 * souhrn_prumer(x, X[0]) for q, x in s.items()}, vaha=v["vaha"], delta=V), varianty=var)
    for jm, den, cil, posun in (("nejvetsi_sila_od_minule_zpravy", 1, OX, 2), ("druhy_den_8h", 2, O8, 2)):
        Y = radky(P, den, {"ok"}, "", "")
        try: X2, s2, _, V2 = rozbor(Y, O8, cil, posun); vys[jm] = dict(podily={q: 100 * souhrn_prumer(x, X2[0]) for q, x in s2.items()}, delta=V2, zaver=zaver(V2["kombinace"]))
        except (TypeError, ValueError) as e: vys[jm] = f"nelze spočítat: {e}"
    # nevypadly těžší dny? setrvalost s pevnou výsečí 135° na použitých a vyřazených polích
    for jm, st in (("pouzita", {"ok"}), ("vyrazena", {"spor", "barva", "bez smeru", "nadpis"})):
        q = [(dt.date.fromisoformat(r["datum"]).toordinal() - D0, r["kraj"]) for r in P if r["den"] == "1" and r["stav"] in st]
        de, k = map(np.array, zip(*q)) if q else (np.array([], int), np.array([])); m = pouzitelne(de, k, O8, O8, 1) if len(de) else []
        if len(de) and m.any(): x, y = vzory(de[m], k[m], O8, O8, 1); u = stred(x); vys[f"setrvalost_135_{jm}"] = [100 * uvnitr(np.round(np.arctan2(u[:, 1], u[:, 0]) / R / 22.5) * 22.5, np.full(len(x), 135.), y).mean(), int(m.sum())]
    (K / "vysledky" / "HLAVNI.json").write_text(json.dumps(vys, ensure_ascii=False, indent=1, default=float)); print(json.dumps(vys, ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__": main()
