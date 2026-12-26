"""Planý poplach, síla a pokrytí hlavního měřítka pro různý počet dnů z měsíce. Každý pokus: jiný výběr let se skutečným deštěm + nové umělé předpovědi
se slovníkem naměřeným ve zkoušce (v 2. období víc opatrných slov)."""
import json, sys
import numpy as np
import umela2 as U
from umela2 import *
def zcasti_nahodne(z, o, rng):
    """třetina jistých výroků dostane „probably“ bez ohledu na jistotu, zbytek opatrnosti je věcný"""
    g = prahy(np.array([.249 - .115, .229 + .115]))(z, o, rng); i = (g == 2) & (rng.random(len(z)) < 1/3); g[i] = 1; return g
T95, T90 = 2.048, 1.701                      # t s 28 stupni volnosti
KOR = 1.05                                    # první umělý běh ukázal, že chyba z vynechávání let je asi o 5 % malá; stejně se násobí i v ostrém běhu
def verdikt(r, s, k, sk):
    """pravidla závěru z PLAN-2.md: hlavní číslo r a jeho chyba s, kontrola „ano/ne“ k a její chyba sk (obě chyby už krát KOR)"""
    if abs(r - k) > 3: return "nerozhodnuto"           # obě měřítka se rozcházejí: slovo „probably“ nebo tvar šumu je jiný, než měřítko předpokládá
    if r - T95*s > 0 and r >= 3 and k - T90*sk > 0: return "zlepšila"
    if r + T95*s < 0 and r <= -3 and k + T90*sk < 0: return "zhoršila"
    if abs(r) + T90*s < 3 and abs(k) + T90*sk < 3: return "nehnula"
    return "nerozhodnuto"
def losroku(o, rng):
    """15 let s vracením; každý vylosovaný rok je samostatný blok"""
    d = U.D0[o]; rok = d["WAS"][1]; v = rng.choice(np.unique(rok), len(np.unique(rok))); ix = [np.flatnonzero(rok == x) for x in v]; idx = np.concatenate(ix); bl = np.repeat(np.arange(len(v)), [len(i) for i in ix])
    U.D[o] = {m: (np.arange(len(idx)), bl, d[m][2][idx], d[m][3][idx]) for m in M}; U.Q[o] = {m: U.Q0[o][m][idx] for m in M}
def vyber(o, k, rng):
    """náhodných k dnů z každého měsíce"""
    bl, X = U.D[o]["WAS"][1], U.D[o]["WAS"][2]; mes = bl*12 + X[:, :12].argmax(1); u = rng.random(len(mes)); por = np.empty(len(mes)); 
    for x in np.unique(mes): i = np.flatnonzero(mes == x); por[i[np.argsort(u[i])]] = np.arange(len(i))
    return por < k
def pokus(a1, a2, sl2, ks, rng, sv="normální", chyby=(0, 0)):
    losroku(1, rng); losroku(2, rng); g = [predpoved(1, a1, S1, rng, sv), predpoved(2, a2, sl2, rng, sv)]
    for x, c in zip(g, chyby):                 # chyby čtení: náhodný stupeň místo správného
        if c:
            for m in M: i = rng.random(len(x[m])) < c; x[m][i] = rng.integers(0, 3, i.sum())
    out = {}
    for k in ks:
        gk = g
        if k < 31:
            gk = []
            for o, x in zip((1, 2), g): ok = vyber(o, k, rng); gk.append({m: np.where(ok, x[m], np.nan) for m in M})
        h = hlavni(U.D[1], U.D[2], *gk); c = hlavni(U.D[1], U.D[2], *gk, 1); s = KOR * h["chyba"]; out[k] = (h["rozdil"], s, c["rozdil"], verdikt(h["rozdil"], s, c["rozdil"], KOR * c["chyba"]))
    return out
if __name__ == "__main__":
    K = int(sys.argv[1]); U.D0, U.Q0 = dict(U.D), dict(U.Q); cast = int(sys.argv[2]); rng = np.random.default_rng(7 + cast); vys = {}      # část 0 a 1 běží zvlášť
    mr = np.array([.8, 1., 1.1, 1.2, 1.3, 1.4, 1.5, 1.7]); hod = {sv: [body_a(a, sv) for a in mr] for sv in ("normální", "šikmé", "podle množství", "déšť jistější")}
    A = lambda b, sv="normální": float(np.interp(b, hod[sv], mr))
    ks = (8, 10, 15, 20, 31); sc = [(f"skutečný rozdíl {e}", e, S2, ks, "normální", (0, 0)) for e in (0, 3, 4, 5, 6)] + [("0, „probably“ náhodně", 0, nahodne_opatrne, (31,), "normální", (0, 0)), ("0, šikmý šum", 0, S2, (31,), "šikmé", (0, 0)), ("0, silný déšť snáz", 0, S2, (31,), "podle množství", (0, 0)), ("0, déšť jistější", 0, S2, (31,), "déšť jistější", (0, 0)), ("0, chyby čtení 1 a 3 %", 0, S2, (31,), "normální", (.01, .03))]
    sc += [("0, „probably“ zčásti náhodně", 0, zcasti_nahodne, (31,), "normální", (0, 0))]
    for jm, e, sl, kk, sv, ch in [x for i, x in enumerate(sc) if i % 2 == cast]:
        a1, a2 = A(20, sv), A(20 + e, sv); v = [pokus(a1, a2, sl, kk, rng, sv, ch) for _ in range(K)]
        for k in kk:
            r = np.array([x[k][0] for x in v]); s = np.array([x[k][1] for x in v]); ve = [x[k][3] for x in v]
            vys[f"{jm} | {k if k < 31 else 'všechny'} dnů v měsíci"] = z = dict(prumer=round(r.mean(), 2), skutecna_chyba=round(r.std(ddof=1), 2), hlasena_chyba=round(float(np.sqrt((s**2).mean())), 2), pokryti95=round(100*np.mean(abs(r-e) < T95*s), 1), pokryti90=round(100*np.mean(abs(r-e) < T90*s), 1), **{w: round(100*ve.count(w)/K, 1) for w in ("zlepšila", "nehnula", "zhoršila", "nerozhodnuto")})
            z = {a: float(b) for a, b in z.items()}; vys[f"{jm} | {k if k < 31 else 'všechny'} dnů v měsíci"] = z; print(jm, k, z, flush=True)
        json.dump(vys, open(Z / f"data/plan2-sila-{cast}.json", "w"), ensure_ascii=False, indent=1, default=float)
