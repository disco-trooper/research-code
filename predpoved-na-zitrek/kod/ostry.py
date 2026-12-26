"""Ostrý běh podle PLAN-2.md. Spojit předpovědi s deštěm smí jen tento program a jen když existuje vysledky/SCHVALENO-2.txt od oponenta.
ostry.py KOLA            meze čtení, falešný test a chyba; výsledek se při méně než 31 kolech neukáže
ostry.py KOLA konecny    totéž a výsledek, jen jednou; rozsah se tím uzavře a už se nerozšiřuje
ostry.py zkus            totéž celé na umělých předpovědích (bez skutečných), kontroluje vložený rozdíl 5 bodů a zámek"""
import collections, json, pathlib, sys, time
import numpy as np
from meritko2 import hlavni
from sila2 import verdikt, T95, T90, KOR
Z = pathlib.Path(__file__).resolve().parent.parent; OBL = "WAS MD NJ EPA ENY WNY VA OH".split()
def konecne(A, B, C):
    """platí stupeň, na kterém se shodnou dvě ze tří čtení (program, druhé čtení, třetí čtení); jinak pole chybí"""
    out = {}
    for k in A:
        h = [x for x in (A[k][0], B.get(k), C.get(k)) if x is not None]; c = collections.Counter(h).most_common(1)
        out[k] = c[0][0] if c and c[0][1] >= 2 and c[0][0] in (0, 1, 2) else None
    return out
def meze_cteni(A, B, C, F, ob, kontrola):
    m = {}; ano = lambda x: None if x in (None, 9) else x > 0
    for o in "12":
        dny = [d for d in ob if ob[d] == o]; pouz = np.mean([sum(F[d, x] is not None for x in OBL) >= 7 for d in dny])
        s = [ano(A[k][0]) == ano(B[k]) for k in A if ob[k[0]] == o and ano(A[k][0]) is not None and ano(B.get(k)) is not None]
        t = [ano(C[k]) != ano(F[k]) for k in kontrola if ob[k[0]] == o and C.get(k) is not None]
        m[o] = dict(listu=len(dny), pouzitelnych=round(100*pouz, 1), shoda_program_a_model=round(100*np.mean(s), 1), kontrolnich=len(t), kontrola_chyb_procent=round(100*np.mean(t), 1) if t else None)
    m["O1"] = all(m[o]["pouzitelnych"] >= 90 for o in "12"); m["O2"] = all(m[o]["shoda_program_a_model"] >= 95 for o in "12"); m["O3"] = all(m[o]["kontrolnich"] >= 140 and m[o]["kontrola_chyb_procent"] <= 3 for o in "12"); return m
def pole(F, D):
    """konečné stupně jako řady po dnech"""
    import datetime as dt; from stanice import T0
    g = []
    for o in (1, 2):
        t = D[o]["WAS"][0]; ix = {(T0 + dt.timedelta(int(x))).strftime("%Y%m%d"): i for i, x in enumerate(t)}; h = {m: np.full(len(t), np.nan) for m in OBL}
        for (d, m), v in F.items():
            if d in ix and v is not None: h[m][ix[d]] = v
        g.append(h)
    return g
def prehozene(D, g, seed=3):
    """falešný test: předpovědi se uvnitř období přehodí mezi roky (stejný měsíc); rozlišení musí zmizet"""
    r = np.random.default_rng(seed); out = []
    for o, h in zip((1, 2), g):
        X = D[o]["WAS"][2]; mes = X[:, :12].argmax(1); n = {m: np.full(len(mes), np.nan) for m in OBL}
        for q in range(12): i = np.flatnonzero((mes == q) & ~np.isnan(h["WAS"])); j = r.permutation(i); [n[m].__setitem__(i, h[m][j]) for m in OBL]
        out.append(n)
    return out
def vyznam(D, g):
    """kde mezi „bez deště“ (0) a „déšť bez výhrady“ (1) leží skutečná četnost deště po opatrných slovech; u náhodně přidávaného „probably“ by byla 1"""
    out = []
    for o, h in zip((1, 2), g):
        f = [np.nanmean(np.concatenate([D[o][m][3][h[m] == k] for m in OBL])) for k in (0, 1, 2)]; out.append(float((f[1] - f[0]) / (f[2] - f[0])))
    return out
def vypocet(D, g, ukaz, kam):
    f = hlavni(D[1], D[2], *prehozene(D, g)); r = dict(falesny_test=[round(x, 2) for x in f["obdobi"]]); r["O4"] = max(abs(x) for x in f["obdobi"]) <= 1
    if not r["O4"]: print("ZASTAVIT: falešný test", r); return r
    h = hlavni(D[1], D[2], *g); h["chyba"] *= KOR; r["chyba"] = round(h["chyba"], 2)
    if not ukaz: r["dal"] = "výsledek se neukazuje: buď doplnit další kola, nebo prohlásit tento rozsah za konečný (ostry.py KOLA konecny)"; print(r); return r
    k = hlavni(D[1], D[2], *g, 1); k["chyba"] *= KOR; s = hlavni(D[1], D[2], *g, 2)
    r.update(rozdil=h["rozdil"], interval95=[h["rozdil"] - T95*h["chyba"], h["rozdil"] + T95*h["chyba"]], interval90=[h["rozdil"] - T90*h["chyba"], h["rozdil"] + T90*h["chyba"]], obdobi=h["obdobi"], oblasti=h["oblasti"], kontrola_ano_ne=k["rozdil"], kontrola_chyba=k["chyba"], jen_bez_vyhrady=s["rozdil"], vyznam_opatrnych_slov=vyznam(D, g), zaver=verdikt(h["rozdil"], h["chyba"], k["rozdil"], k["chyba"]), stav="PŘEDBĚŽNÉ, dokud člověk nesplní mez O5")
    kam.write_text(json.dumps(r, ensure_ascii=False, indent=1, default=float)); print(json.dumps(r, ensure_ascii=False, indent=1, default=float)); return r
if __name__ == "__main__":
    if sys.argv[1] == "zkus":
        import os, subprocess, tempfile, umela2 as U
        r = np.random.default_rng(11); tmp = pathlib.Path(tempfile.mkdtemp()); assert not (Z / "vysledky/SCHVALENO-2.txt").exists() and subprocess.run([sys.executable, __file__, "1"], capture_output=True).returncode == 3, "zámek nedrží"
        g = [U.predpoved(1, 1.245, U.S1, r), U.predpoved(2, 1.41, U.S2, r)]; import datetime as dt; from stanice import T0
        P_ = {(o, i): (T0 + dt.timedelta(int(x))).strftime("%Y%m%d") for o in (1, 2) for i, x in enumerate(U.D[o]["WAS"][0])}; F0 = {(P_[o, i], m): int(g[o-1][m][i]) for (o, i) in P_ for m in OBL}; ob = {P_[k]: str(k[0]) for k in P_}
        ch = lambda p: {k: (int(r.integers(0, 3)) if r.random() < p else v) for k, v in F0.items()}; A = {k: (v, False) for k, v in ch(.04).items()}; B = ch(.02); C3 = {k: v for k, v in ch(.01).items() if A[k][0] != B[k]}
        sh = [k for k in A if A[k][0] == B[k]]; kon = [sh[i] for i in r.choice(len(sh), 400, replace=False)]; C3.update({k: F0[k] for k in kon}); F = konecne(A, B, C3); print("chybných konečných polí %", round(100*np.mean([F[k] is not None and F[k] != F0[k] for k in F]), 2), meze_cteni(A, B, C3, F, ob, kon))
        assert vypocet(U.D, pole(F, U.D), False, tmp / "a.json").get("rozdil") is None, "výsledek prozrazen předčasně"
        v = vypocet(U.D, pole(F, U.D), True, tmp / "b.json"); assert abs(v["rozdil"] - 5) < 3 * v["chyba"]; print("zkouška programu v pořádku"); raise SystemExit
    if not (Z / "vysledky/SCHVALENO-2.txt").exists(): print("Zamčeno: chybí vysledky/SCHVALENO-2.txt od oponenta."); raise SystemExit(3)
    kam = Z / "vysledky/VYSLEDEK-2.json"
    if kam.exists(): print("Výsledek už byl spočítán, podruhé se nepočítá."); raise SystemExit(4)
    from davky import listy, tsv, program, kontrolni; import umela2 as U
    kola = int(sys.argv[1]); ob = dict(listy(kola)); A = program(ob); B = tsv("cteni2"); C3 = tsv("cteni3"); kon = kontrolni(A, B, ob); ch2 = [k for k in A if k not in B]; ch3 = [k for k in A if (A[k][0] != B.get(k) or k in kon) and k not in C3]
    if ch2 or ch3: print("NEDOČTENO, nic se nevyhodnotilo: druhé čtení", len(ch2), "polí, třetí čtení", len(ch3), "polí", ch2[:3], ch3[:3]); raise SystemExit(6)
    F = konecne(A, B, C3); m = meze_cteni(A, B, C3, F, ob, kon); print(json.dumps(m, ensure_ascii=False, indent=1)); (Z / "vysledky/ostry-meze.json").write_text(json.dumps(m, ensure_ascii=False, indent=1))
    if not (m["O1"] and m["O2"] and m["O3"]): print("ZASTAVIT: nesplněná mez čtení, s deštěm se nic nespojilo."); raise SystemExit(5)
    vypocet(U.D, pole(F, U.D), kola >= 31 or sys.argv[2:] == ["konecny"], kam)
