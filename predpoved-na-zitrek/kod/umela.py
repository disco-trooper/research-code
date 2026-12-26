"""Umělé předpovědi na skutečném dešti: zkreslení, chyba a síla hlavního měřítka. Žádná skutečná předpověď se nečte."""
import json, sys, pathlib
import numpy as np
from meritko import data, uspora, MESTA
Z = pathlib.Path(__file__).resolve().parent.parent
D = data(); r = np.random.default_rng(20261225)

def predpoved(d, a, podil, rng):
    """latentní jistota = a * skutečný déšť + šum (zčásti společný všem městům); podil = podíl stupňů 1 a 2"""
    n = len(d["WAS"][0]); spol = rng.normal(size=n); g = {}
    for m in MESTA:
        z = a * np.nan_to_num(d[m][3], nan=0.33) + np.sqrt(.5) * spol + np.sqrt(.5) * rng.normal(size=n)
        p = podil if podil.ndim == 2 else np.tile(podil, (n, 1))
        s = np.empty(n)
        for q in np.unique(p, axis=0):
            k = (p == q).all(1); h1, h2 = np.quantile(z[k], [1 - q.sum(), 1 - q[1]]); s[k] = (z[k] > h1).astype(int) + (z[k] > h2)
        g[m] = s
    return g

def losroku(d, rng):
    """jiný výběr let se skutečným deštěm; rok si nechává původní jméno, takže se kopie vynechávají spolu"""
    roky = np.unique(d["WAS"][1]); v = rng.choice(roky, len(roky)); idx = np.concatenate([np.flatnonzero(d["WAS"][1] == x) for x in v])
    return {m: tuple(q[idx] for q in d[m]) for m in d}

d1 = {m: D[1, m] for m in MESTA}; d2 = {m: D[2, m] for m in MESTA}
# podíly stupňů 1 a 2 naměřené ve zkoušce (vysledekA.py); podíly nic neříkají o úspěšnosti
P, P2 = np.array([.116, .241]), np.array([.249, .229])
def pr(d, a, p=P, n=12, s=1): return np.mean([uspora(d, predpoved(d, a, p, np.random.default_rng(s + i))) for i in range(n)])
def najdi(d, cil):
    lo, hi = 0., 4.
    for _ in range(11):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if pr(d, mid) < cil else (lo, mid)
    return (lo + hi) / 2

if __name__ == "__main__":
    K = int(sys.argv[1]); vys = {}
    a1 = najdi(d1, 20.); print("a1", a1, "úspora", pr(d1, a1), flush=True)
    slov = lambda n: np.where((np.arange(n) < n // 2)[:, None], P, P2)
    for roz in (0, 3, 6):
        a2 = najdi(d2, 20. + roz)
        for jm, p2 in (("stejný slovník", P), ("slovník 2. období", P2), ("změna uprostřed", slov(len(d2["WAS"][0])))):
            f = [(predpoved(d2, a2, p2, r), predpoved(d1, a1, P, r)) for _ in range(K)]
            x = [uspora(d2, g2) - uspora(d1, g1) for g2, g1 in f]
            an = lambda g: {m: 2 * (v > 0) for m, v in g.items()}                 # jen „déšť ano/ne“
            xa = [uspora(d2, an(g2)) - uspora(d1, an(g1)) for g2, g1 in f]
            y = []
            for _ in range(K if jm == "stejný slovník" else 0):
                e2, e1 = losroku(d2, r), losroku(d1, r); y.append(uspora(e2, predpoved(e2, a2, P, r)) - uspora(e1, predpoved(e1, a1, P, r)))
            vys[f"{roz} {jm}"] = dict(prumer=round(float(np.mean(x)), 2), zkresleni=round(float(np.mean(x)) - roz, 2), chyba_sum=round(float(np.std(x, ddof=1)), 2), chyba_s_roky=round(float(np.std(y, ddof=1)), 2) if y else None, ano_ne=round(float(np.mean(xa)), 2))
            print(roz, jm, vys[f"{roz} {jm}"], flush=True)
    json.dump(vys, open(Z / "vysledky/umela.json", "w"), ensure_ascii=False, indent=1)
