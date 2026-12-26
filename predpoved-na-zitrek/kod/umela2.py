"""Umělé předpovědi na skutečném dešti pro PLAN-2. Skutečné předpovědi se tu s deštěm NIKDE nespojují: ze zkoušky se berou jen podíly stupňů
a to, jak se předpovědi osmi oblastí podobají navzájem."""
import json, sys, pathlib, csv, datetime as dt
import numpy as np
from meritko import MESTA, ZAPAD, ST, OBD
from meritko2 import *
from stanice import rada, T0, N
Z = pathlib.Path(__file__).resolve().parent.parent; M = list(MESTA)
P1, P2 = np.array([.116, .241]), np.array([.249, .229])          # podíly stupňů 1 a 2 ve zkoušce
def mnozstvi(i):
    a = np.full(N, np.nan)
    for r in csv.reader(open(Z / f"data/stanice/{i}.csv")):
        if r[2] == "PRCP" and not r[5]:
            k = (dt.date(int(r[1][:4]), int(r[1][4:6]), int(r[1][6:])) - T0).days
            if 0 <= k < N: a[k] = float(r[3])
    return a
def data():
    """{období: {oblast: (t, rok, X, O)}}, množství zítřejšího deště zvlášť"""
    r = {i: rada(i) for i in {*MESTA.values(), *ST.values()}}; dny = [T0 + dt.timedelta(i) for i in range(N)]
    mes = np.array([d.month - 1 for d in dny]); rok = np.array([d.year if d < dt.date(1911, 1, 1) else (d - dt.timedelta(212)).year for d in dny]); D, Q = {}, {}
    for o, (a, b) in OBD.items():
        t = np.arange(max(1, (a - T0).days), min(N - 1, (b - T0).days + 1)); D[o], Q[o] = {}, {}
        for m, s in MESTA.items():
            X = np.column_stack([np.eye(12)[mes[t]]] + [np.nan_to_num(r[q][t-1], nan=np.nanmean(r[q])) for q in [s] + [ST[z] for z in ZAPAD[m].split()]])
            D[o][m] = (t, rok[t], X, r[s][t+1]); Q[o][m] = np.nan_to_num(mnozstvi(s)[t+1])
    return D, Q
D, Q = data()
def podobnost():
    """korelace šumu mezi oblastmi: ze shody předpovědí mezi oblastmi ve zkoušce po odečtení společného deště"""
    import vysledekA; A, S, moje, mimo = vysledekA.ctenia(); ds = sorted({d for d, _ in A if d not in mimo}); G = np.array([[np.nan if A[d, m][0] not in (0, 1, 2) else A[d, m][0] for m in M] for d in ds]); G = G[~np.isnan(G).any(1)] >= 1
    r = np.random.default_rng(0); R = np.eye(8); u = r.normal(size=(2, 40000)); mr = np.linspace(-.2, .98, 60)
    for i in range(8):
        for j in range(i):
            hi, hj = [np.quantile(u[0], 1 - G[:, k].mean()) for k in (i, j)]; f = [np.mean((u[0] > hi) & (x*u[0] + np.sqrt(1-x*x)*u[1] > hj)) for x in mr]; R[i, j] = R[j, i] = np.interp(np.mean(G[:, i] & G[:, j]), f, mr)
    O = np.array([np.nan_to_num(np.concatenate([D[1][m][3], D[2][m][3]]), nan=.33) for m in M]); a = 1.2; C = a*a*np.cov(O); T = R * np.sqrt(np.outer(1 + np.diag(C), 1 + np.diag(C))) - C
    w, V = np.linalg.eigh(T); T = V @ np.diag(np.clip(w, .02, None)) @ V.T; s = np.sqrt(np.diag(T)); return T / np.outer(s, s)
RS = podobnost(); LS = np.linalg.cholesky(RS)

def sum_(n, rng, ar=.3):
    e = rng.normal(size=(n, 8)) @ LS.T; z = np.empty_like(e); z[0] = e[0]; k = np.sqrt(1 - ar*ar)
    for i in range(1, n): z[i] = ar*z[i-1] + k*e[i]
    return z
def predpoved(o, a, slov, rng, sv="normální", zav=0., idx=None):
    """latentní příklon k dešti = a·(zítra pršelo) + zav·(včera pršelo) + šum; slova ho dělí prahy. slov(pořadí, z) vrátí stupně"""
    d = D[o]; n = len(d["WAS"][0]); e = sum_(n, rng); g = {}
    for i, m in enumerate(M):
        O = np.nan_to_num(d[m][3], nan=.33); s = O; x = e[:, i]
        if sv == "těžké konce": x = np.sign(x) * (np.abs(x) ** 1.35) * .85
        if sv == "šikmé": x = (np.exp(.45 * x) - 1.107) / .53
        if sv == "šikmé opačně": x = -(np.exp(-.45 * x) - 1.107) / .53
        if sv == "podle množství": s = O * np.log1p(Q[o][m] / 25) / 1.05 + .35 * O
        if sv == "déšť méně jistý": x = x * np.where(O > .5, 1.3, 1)
        if sv == "déšť jistější": x = x * np.where(O > .5, 1/1.3, 1)
        g[m] = (slov[m] if isinstance(slov, dict) else slov)(a*s + zav*d[m][2][:, 12] + x, o, rng).astype(float)
    return g
def prahy(p):
    def f(z, o, rng): h1, h2 = np.quantile(z, [1 - p.sum(), 1 - p[1]]); return (z > h1).astype(int) + (z > h2)
    return f
def nahodne_opatrne(z, o, rng):
    """déšť se zmíní ve 48 %, „probably“ se ale přidává bez ohledu na jistotu"""
    h = np.quantile(z, 1 - P2.sum()); return np.where(z > h, np.where(rng.random(len(z)) < P2[0] / P2.sum(), 1, 2), 0)
def zpulky(z, o, rng):
    n = len(z); a = prahy(P1)(z, o, rng); b = prahy(P2)(z, o, rng); return np.where(np.arange(n) < n//2, a, b)
def sezona(z, o, rng):
    """opatrná slova přibudou jen v teplé půlce roku, prahy se tam posunou víc"""
    mes = D[o]["WAS"][2][:, :12].argmax(1); t = (mes >= 3) & (mes <= 8); g = np.empty(len(z), int); g[~t] = prahy(P1)(z[~t], o, rng); g[t] = prahy(np.array([.38, .22]))(z[t], o, rng); return g
S1, S2 = prahy(P1), prahy(P2)
def podle_oblasti(o):
    """podíly stupňů každé oblasti zvlášť, jak vyšly ve zkoušce"""
    import vysledekA; A, S, moje, mimo = vysledekA.ctenia(); f = {}
    for m in M: v = np.array([x[0] for (d, q), x in A.items() if q == m and d not in mimo and (d < "1911") == (o == 1) and x[0] in (0, 1, 2)]); f[m] = prahy(np.array([np.mean(v == 1), np.mean(v == 2)]))
    return f

def body_a(a, sv="normální", zav=0.):
    """kolik bodů dá schopnost a při stejném slovníku (velký vzorek, obě období)"""
    r = np.random.default_rng(5); return np.mean([np.mean(hlavni(D[1], D[2], predpoved(1, a, S1, r, sv, zav), predpoved(2, a, S1, r, sv, zav))["obdobi"]) for _ in range(3)])
def najdi(cil, sv="normální", zav=0.):
    x = np.array([.5, .8, 1.1, 1.4, 1.8, 2.3]); return float(np.interp(cil, [body_a(a, sv, zav) for a in x], x))
def vsechna(g1, g2):
    h = hlavni(D[1], D[2], g1, g2)
    return dict(hlavni=h["rozdil"], ano_ne=hlavni(D[1], D[2], g1, g2, 1)["rozdil"], bez_vyhrady=hlavni(D[1], D[2], g1, g2, 2)["rozdil"], skupiny=skupiny(D[2], g2) - skupiny(D[1], g1), informace=informace(D[2], g2) - informace(D[1], g1), cetnost=stejna_cetnost(D[1], D[2], g1, g2))

if __name__ == "__main__":
    K = int(sys.argv[1]); r = np.random.default_rng(20261226); out = {}
    print("korelace šumu mezi oblastmi", RS.round(2).tolist())
    A = {b: najdi(b) for b in (10, 20, 30)}; print("a", A, flush=True)
    sc = [("stejný slovník", 20, "normální", S1, 0, 0), ("víc opatrných slov (jako ve zkoušce)", 20, "normální", S2, 0, 0), ("totéž, slabá předpověď", 10, "normální", S2, 0, 0), ("totéž, silná předpověď", 30, "normální", S2, 0, 0),
          ("opačně: slov ubude", 20, "normální", "opak", 0, 0), ("změna uprostřed období", 20, "normální", zpulky, 0, 0), ("jen v teplé půlce roku", 20, "normální", sezona, 0, 0), ("„probably“ náhodně", 20, "normální", nahodne_opatrne, 0, 0),
          ("víc se drží včerejška", 20, "normální", S2, 0, .6), ("těžké konce", 20, "těžké konce", S2, 0, 0), ("šikmý šum", 20, "šikmé", S2, 0, 0), ("šikmý šum na druhou stranu", 20, "šikmé opačně", S2, 0, 0), ("silný déšť snáz", 20, "podle množství", S2, 0, 0), ("déšť méně jistý", 20, "déšť méně jistý", S2, 0, 0), ("déšť jistější", 20, "déšť jistější", S2, 0, 0), ("podíly podle oblastí", 20, "normální", "oblasti", 0, 0)]
    kam = Z / "vysledky/plan2-posun.json"; out = json.load(open(kam)) if len(sys.argv) > 2 else {}
    for jm, b, sv, sl, z1, z2 in sc:
        if len(sys.argv) > 2 and sys.argv[2] not in jm: continue
        a = A[b] if sv == "normální" else najdi(b, sv); v = []
        for _ in range(K):
            g1 = predpoved(1, a, S2 if sl == "opak" else podle_oblasti(1) if sl == "oblasti" else S1, r, sv, z1); g2 = predpoved(2, a, S1 if sl == "opak" else podle_oblasti(2) if sl == "oblasti" else sl, r, sv, z2); v.append(vsechna(g1, g2))
        out[jm] = {k: round(float(np.mean([x[k] for x in v])), 2) for k in v[0]}; print(jm, out[jm], flush=True)
    json.dump(out, open(kam, "w"), ensure_ascii=False, indent=1)
