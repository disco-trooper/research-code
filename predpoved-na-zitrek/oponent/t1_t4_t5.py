"""T1, T4, T5 a část T2 (bez sporných polí). Vlastní výpočet měřítka: plný probit po vynechání každého roku, převod na body přímo hledáním prahu.
Z autorova programu se bere jen načtení deště (stanice, meritko.data) a tabulka stanic."""
import csv, gzip, sys, json, re, glob, pathlib, datetime as dt
import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq
K = pathlib.Path(sys.argv[1]); sys.path.insert(0, str(K / "kod"))
import meritko as me
from stanice import T0, N
OBL = list(me.MESTA); T95, T90 = 2.048, 1.701
R = list(csv.DictReader(gzip.open(K / "vysledky/cteni-ostre.csv.gz", "rt")))
def mm(i):
    a = np.full(N, np.nan)
    for r in csv.reader(open(K / f"data/stanice/{i}.csv")):
        if r[2] == "PRCP" and not r[5]:
            k = (dt.date(int(r[1][:4]), int(r[1][4:6]), int(r[1][6:])) - T0).days
            if 0 <= k < N: a[k] = float(r[3]) / 10
    return a
MM = {i: mm(i) for i in {*me.MESTA.values(), *me.ST.values()}}
DNY = [T0 + dt.timedelta(i) for i in range(N)]; MES = np.array([d.month - 1 for d in DNY]); ROK = np.array([d.year if d < dt.date(1911, 1, 1) else (d - dt.timedelta(212)).year for d in DNY]); IX = {d.strftime("%Y%m%d"): i for i, d in enumerate(DNY)}
def mokro(prah): return {i: np.where(np.isnan(a), np.nan, a > prah) for i, a in MM.items()}
def data(prah=.254, roky=None):
    r = mokro(prah); D = {}
    for o, (a, b) in me.OBD.items():
        t = np.arange(max(1, (a - T0).days), min(N - 1, (b - T0).days + 1))
        if roky: t = t[np.isin(ROK[t], roky[o])]
        D[o] = {m: (t, ROK[t], np.column_stack([np.eye(12)[MES[t]]] + [np.nan_to_num(r[q][t-1], nan=np.nanmean(r[q])) for q in [s] + [me.ST[z] for z in me.ZAPAD[m].split()]]), r[s][t+1]) for m, s in me.MESTA.items()}
    return D
def stupne(vyber=lambda r: r["konecne"]):
    G = {m: np.full(N, np.nan) for m in OBL}
    for r in R:
        v = vyber(r)
        if v in ("0", "1", "2", 0, 1, 2): G[r["oblast"]][IX[r["den"]]] = float(v)
    return G
def probit(D, s, b=None):
    b = np.zeros(D.shape[1]) if b is None else b
    for _ in range(50):
        e = np.clip(D @ b, -7, 7); p = np.clip(norm.cdf(e), 1e-9, 1-1e-9); f = norm.pdf(e); w = f*f/(p*(1-p)); k = np.linalg.lstsq((D*w[:, None]).T @ D, D.T @ (f*(s-p)/(p*(1-p))), rcond=None)[0]; b = b + k
        if abs(k).max() < 1e-7: break
    return b
def prevod(X, O, b, q):
    """body: kolik procent čtvercové chyby lineárního pravidla ubere výrok s pravděpodobností Phi(Xb+aO+c), střed q"""
    Or = O - X @ np.linalg.lstsq(X, O, rcond=None)[0]; Q, _ = np.linalg.qr(X); e = X @ b; m = np.linspace(-.5, 4, 31); h = []
    for a in m:
        c = brentq(lambda c: norm.cdf(e + a*O + c).mean() - q, -15, 15); p = norm.cdf(e + a*O + c); pr = Q.T @ p; h.append(np.sign(a) * 100 * (p @ Or)**2 / ((Or @ Or) * (p.sum() - pr @ pr)))
    return lambda a: np.interp(a, m, h)
def mira(D, G, druh):
    J = {1: [], 2: []}; H = []
    for m in OBL:
        v = []
        for o in (1, 2):
            t, rok, X, O = D[o][m]; g = G[m][t]; ok = ~np.isnan(O) & ~np.isnan(g); v.append((X[ok], O[ok], g[ok], rok[ok]))
        sh = [(np.mean(x[2] >= 1), np.mean(x[2] == 2)) for x in v]
        q = dict(hl=(max(s[1] for s in sh) + min(s[0] for s in sh))/2, an=np.mean([s[0] for s in sh]), bez=np.mean([s[1] for s in sh]))[druh]; est = []
        for (X, O, g, rok), s in zip(v, sh):
            z1, z2 = norm.ppf(s[0]), norm.ppf(s[1]); w = dict(an=0., bez=1.).get(druh, float(np.clip((norm.ppf(q) - z1)/(z2 - z1), 0, 1)))
            Dm = np.column_stack([X, O]); b = 0; j = 0
            for k, wk in ((1, 1-w), (2, w)):
                if wk == 0: continue
                y = (g >= k).astype(float); b0 = probit(Dm, y); b = b + wk*b0; j = j + wk*np.array([probit(Dm[rok != r], y[rok != r], b0)[-1] for r in np.unique(rok)])
            est.append((b, j))
        P = prevod(np.vstack([x[0] for x in v]), np.concatenate([x[1] for x in v]), (est[0][0][:-1] + est[1][0][:-1])/2, q); H.append([float(P(e[0][-1])) for e in est]); [J[o].append(P(e[1])) for o, e in zip((1, 2), est)]
    H = np.array(H); se = np.sqrt(sum((len(x := np.mean(J[o], axis=0)) - 1)/len(x) * ((x - x.mean())**2).sum() for o in (1, 2))) * 1.05; n = min(len(J[o][0]) for o in (1, 2))
    return dict(zmena=round(float((H[:, 1]-H[:, 0]).mean()), 2), se=round(float(se), 2), obdobi=H.mean(0).round(2).tolist(), oblasti={m: x.round(1).tolist() for m, x in zip(OBL, H)}, let_=n)
def tri(jm, D, G, druhy=("hl", "an", "bez")):
    out = {}
    for d in druhy:
        x = mira(D, G, d); out[d] = x; t = T95 if x["let_"] >= 15 else 2.18; u = T90 if x["let_"] >= 15 else 1.78
        print(f"{jm:46s} {d:3s} {x['zmena']:+.2f} se {x['se']:.2f} 95% {x['zmena']-t*x['se']:+.2f} až {x['zmena']+t*x['se']:+.2f} 90% {x['zmena']-u*x['se']:+.2f} až {x['zmena']+u*x['se']:+.2f} období {x['obdobi']}", flush=True)
    return out
if __name__ == "__main__":
    D = data(); G = stupne()
    print("== T1"); v = tri("celek", D, G); print(v["hl"]["oblasti"]); print("bez WAS", np.mean([v["hl"]["oblasti"][m] for m in OBL if m != "WAS"], axis=0).round(2))
    n = len(R); sp = lambda r: r["program"] != r["konecne"] and r["druhe"] == r["treti"] == r["konecne"] != "" and r["kontrolni"] == "0"
    print("polí", n, "listů", len({r["den"] for r in R}), "dva modely proti programu", sum(map(sp, R)), round(100*sum(map(sp, R))/n, 2))
    for o in "12":
        k = [r for r in R if r["obdobi"] == o]; print("období", o, "chybí konečné %", round(100*np.mean([r["konecne"] not in ("0", "1", "2") for r in k]), 2), "stupně %", [round(100*np.mean([r["konecne"] == s for r in k]), 1) for s in "012"])
    for o in (1, 2):
        A = np.concatenate([np.column_stack([G[m][D[o][m][0]], D[o][m][3]]) for m in OBL]); A = A[~np.isnan(A).any(1)]; f = A[:, 0] >= 1; y = A[:, 1] > 0
        print("období", o, "správně ano/ne %", round(100*np.mean(f == y), 1), "bez výhrady=ano %", round(100*np.mean((A[:, 0] == 2) == y), 1), "vždy sucho %", round(100*np.mean(~y), 1), "zachycený déšť %", round(100*np.mean(f[y]), 1), "planý %", round(100*np.mean(~y[f]), 1), "déšť po stupni 0/1/2 %", [round(100*np.mean(y[A[:, 0] == s]), 1) for s in (0, 1, 2)])
    from meritko import uspora
    print("skutečná úspora čtvercové chyby, skupiny slov (měřítko 1. plánu)", [round(uspora(D[o], {m: G[m][D[o][m][0]] for m in OBL}), 2) for o in (1, 2)])
    print("== T2 bez sporných polí"); tri("bez polí dvou modelů proti programu", D, stupne(lambda r: "" if sp(r) else r["konecne"])); tri("jen druhé čtení", D, stupne(lambda r: r["druhe"])); tri("jen program", D, stupne(lambda r: r["program"]))
    print("== T4")
    r = mokro(.254)
    for o in (1, 2):
        t = D[o]["WAS"][0]; dst = [np.nanmean(D[o][m][3]) for m in OBL]; se_ = [np.nanmean(r[s][t+1][r[s][t] == 1]) - np.nanmean(r[s][t+1][r[s][t] == 0]) for s in me.MESTA.values()]; sk = []
        for m in OBL: _, rok, X, y = D[o][m]; ok = ~np.isnan(y); e = me.chyby(X[ok], y[ok], rok[ok]).mean(); e0 = me.chyby(X[ok][:, :12], y[ok], rok[ok]).mean(); sk.append(100*(1 - e/e0))
        print("období", o, "déšť %", np.round(100*np.array(dst), 1).tolist(), round(100*np.mean(dst), 1), "setrvačnost", round(100*np.mean(se_), 1), "pravidlo proti měsíci %", round(np.mean(sk), 2), "podíl ≥1 mm a 2,5 mm %", [round(100*np.mean([np.nanmean(MM[s][t+1] >= p) for s in me.MESTA.values()]), 1) for p in (1, 2.5)])
    for p, jm in ((.95, "déšť aspoň 1 mm"), (2.45, "déšť aspoň 2,5 mm")): tri(jm, data(p), G)
    y1, y2 = sorted(set(D[1]["WAS"][1])), sorted(set(D[2]["WAS"][1])); print(y1, y2)
    def pul(ra, rb, jm):
        """dva výběry let uvnitř téhož období proti sobě"""
        DD = {o: {} for o in (1, 2)}
        for o, ry in ((1, ra), (2, rb)):
            for m in OBL:
                x = D[1][m] if ry[0] < 1911 else D[2][m]; k = np.isin(x[1], ry); DD[o][m] = tuple(z[k] for z in x)
        return tri(jm, DD, G, ("hl", "an"))
    pul(y1[:7], y1[8:], "uvnitř 1. období: 1896–1902 → 1904–1910"); pul(y2[:7], y2[8:], "uvnitř 2. období: 1926–1932 → 1934–1940")
    print("== T5"); cit = {}
    for f in glob.glob(str(K / "data/plny/cteni2/*.tsv")):
        for x in csv.DictReader(open(f, encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE): cit[x["den"].strip(), x["oblast"].strip()] = (x["citace"] or "").lower()
    CAST = re.compile(r"\b(?:in|on|along|near|over|except|by)\b[^;.]*?\b(?:portions?|north\w*|south\w*|east\w*|west\w*|central|interior|coast|mountains?|lakes?|long island)\b|\bportions?\b"); DEST = re.compile(r"\b(rain|snow|shower|thunder|sleet|drizzle|flurr|squall|precip)"); MOZ = re.compile(r"probabl|possib|likel|threat|unsettled| or ")
    cast = {k: bool(CAST.search(c)) for k, c in cit.items()}
    for o in "12":
        k = [r for r in R if r["obdobi"] == o]; print("období", o, "jmenovaná část %", round(100*np.mean([cast[r["den"], r["oblast"]] for r in k]), 1), "z toho s deštěm v citaci %", round(100*np.mean([cast[r["den"], r["oblast"]] and bool(DEST.search(cit[r["den"], r["oblast"]])) for r in k]), 1), "probably v citaci %", round(100*np.mean(["probabl" in cit[r["den"], r["oblast"]] for r in k]), 1), "podle oblastí část %", {m: round(100*np.mean([cast[r["den"], m] for r in k if r["oblast"] == m]), 1) for m in OBL})
    tri("T5a bez polí s jmenovanou částí", D, stupne(lambda r: "" if cast[r["den"], r["oblast"]] else r["konecne"]))
    def bezc(r):
        c = cit[r["den"], r["oblast"]]
        if r["konecne"] not in ("0", "1", "2") or not cast[r["den"], r["oblast"]] or not DEST.search(c): return r["konecne"]
        return max(int(r["konecne"]), 1 if MOZ.search(c) else 2)
    tri("T5b část státu se přehlíží", D, stupne(bezc))
