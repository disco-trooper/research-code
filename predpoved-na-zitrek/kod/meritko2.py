"""Měřítko druhého plánu. Z výroku předpovědi se odhadne ROZLIŠENÍ a: o kolik víc se předpovídač přikláněl k dešti ve dnech, po nichž opravdu pršelo,
než ve dnech se stejným měsícem a stejným včerejším deštěm, po nichž nepršelo. Práh, od kterého píše „déšť“, je v každém období, městě a měsíci volný (probit),
takže opatrnější nebo ochotnější slova a sama nemění. Protože a se může podél prahů lišit, srovnává se při četnosti výroku, kterou obě období opravdu používala. Pak se a převede na srozumitelné body: o kolik procent by předpověď zmenšila čtvercovou chybu
jednoduchého pravidla, kdyby obě období psala „déšť“ stejně často (společný slovník, společné dny). Chyba: vynechávání let."""
import numpy as np
from math import erf
def Phi(x):                                     # distribuční funkce normálního rozdělení (Abramowitz–Stegun 7.1.26, chyba pod 1e-7)
    t = 1 / (1 + .3275911 * np.abs(x) / np.sqrt(2)); e = 1 - ((((1.061405429*t - 1.453152027)*t + 1.421413741)*t - .284496736)*t + .254829592)*t*np.exp(-x*x/2)
    return .5 * (1 + np.sign(x) * e)
def phi(x): return np.exp(-x*x/2) / np.sqrt(2*np.pi)

def probit(D, s, b=None):
    """Newton–Fisher; vrátí odhad, skóre po dnech a informační matici"""
    b = np.zeros(D.shape[1]) if b is None else b.copy()
    for _ in range(30):
        e = np.clip(D @ b, -6, 6); p = np.clip(Phi(e), 1e-7, 1 - 1e-7); f = phi(e); w = f*f / (p*(1-p)); u = f*(s-p) / (p*(1-p))
        H = (D * w[:, None]).T @ D + 1e-6*np.eye(D.shape[1]); k = np.linalg.solve(H, D.T @ u); b += k
        if np.abs(k).max() < 1e-6: break
    return b, u, w

def rozliseni(X, O, s, blok):
    """a a jeho hodnoty po vynechání každého roku (jeden Newtonův krok)"""
    D = np.column_stack([X, O]); b, u, w = probit(D, s); H = (D * w[:, None]).T @ D + 1e-6*np.eye(D.shape[1]); g = D * u[:, None]; j = []
    for r in np.unique(blok):
        k = blok == r; j.append(b[-1] - np.linalg.solve(H - (D[k] * w[k, None]).T @ D[k], g[k].sum(0))[-1])
    return b, np.array(j)

class Prevod:
    """a -> body (procento ušetřené chyby pravidla) na společných dnech a při společné četnosti výroku „déšť“"""
    def __init__(self, X, O, b, q):
        self.e = X @ b; S = X.T @ X / len(O); self.Si = np.linalg.pinv(S); self.Or = O - X @ (self.Si @ (X.T @ O / len(O))); self.v = np.mean(self.Or**2)
        self.m = np.linspace(-.5, 4, 46); self.h = []; c = 0.
        for a in self.m:                        # práh c tak, aby se „déšť“ psal s četností q (Newton, navazuje na předchozí a)
            z = self.e + a * O
            for _ in range(60):
                k = (Phi(z + c).mean() - q) / max(phi(z + c).mean(), 1e-3); c -= np.clip(k, -.5, .5)
                if abs(k) < 1e-7: break
            self.h.append(body(Phi(z + c), X, self.Or, self.v, self.Si) * np.sign(a))
    def __call__(self, a): return np.interp(a, self.m, self.h)
def body(p, X, Or, v, Si):
    m = X.T @ p / len(p); return 100 * np.mean(p * Or)**2 / (v * (p.mean() - m @ Si @ m))

def kvantil(p):                                 # inverzní k Phi
    lo, hi = -8., 8.
    for _ in range(60): c = (lo + hi) / 2; lo, hi = (c, hi) if Phi(c) < p else (lo, c)
    return (lo + hi) / 2

def hlavni(d1, d2, g1, g2, druh="mezi"):
    """d = {oblast: (t, rok, X, O)}, g = {oblast: stupeň 0/1/2/nan}. Vrátí rozdíl období, chybu, hodnoty období a oblastí.
    druh „mezi“ (HLAVNÍ): rozlišení na prahu „jakýkoli déšť“ a na prahu „déšť bez výhrady“ se v každém období proloží na četnost výroku,
      kterou obě období pokrývají (střed mezi větší četností „bez výhrady“ a menší četností „jakýkoli“). Nic se neprodlužuje mimo to, co úřad psal.
    druh 1 (KONTROLA „ano/ne“): jen práh „jakýkoli déšť“, převod na stejnou četnost. druh 2: jen práh „bez výhrady“."""
    A = []
    for m in g1:
        v = []
        for d, g in ((d1, g1), (d2, g2)):
            t, rok, X, O = d[m]; ok = ~np.isnan(O) & ~np.isnan(g[m]); v.append((X[ok], O[ok], g[m][ok], rok[ok]))
        sh = [[np.mean(x[2] >= 1), np.mean(x[2] == 2)] for x in v]
        q = {"mezi": (max(sh[0][1], sh[1][1]) + min(sh[0][0], sh[1][0])) / 2, 1: (sh[0][0] + sh[1][0]) / 2, 2: (sh[0][1] + sh[1][1]) / 2}[druh]; f = []
        for (X, O, s, rok), h in zip(v, sh):
            w = {1: 0., 2: 1.}.get(druh)
            if w is None: z1, z2 = kvantil(h[0]), kvantil(h[1]); w = float(np.clip((kvantil(q) - z1) / (z2 - z1), 0, 1)) if z1 - z2 > 1e-6 else 0.
            c = [(k, rozliseni(X, O, (s >= k).astype(float), rok)) for k in (1, 2) if (w < 1 if k == 1 else w > 0)]; vah = {1: 1 - w, 2: w}
            f.append((sum(vah[k] * x[0] for k, x in c), sum(vah[k] * x[1] for k, x in c)))
        P = Prevod(np.vstack([v[0][0], v[1][0]]), np.concatenate([v[0][1], v[1][1]]), (f[0][0][:-1] + f[1][0][:-1]) / 2, q)
        A.append([(P(b[-1]), P(j)) for b, j in f])
    h = np.array([[x[0] for x in r] for r in A]); se2 = 0
    for o in (0, 1):
        J = np.mean([r[o][1] for r in A], axis=0); n = len(J); se2 += (n-1)/n * ((J - J.mean())**2).sum()
    return dict(rozdil=float((h[:, 1] - h[:, 0]).mean()), chyba=float(np.sqrt(se2)), obdobi=h.mean(0).tolist(), oblasti={m: x.tolist() for m, x in zip(g1, h)}, sv=2*(n-1))

# --- uchazeči, kteří neprošli nebo slouží jen ke srovnání ---
def skupiny(d, g):
    """skupiny slov dostanou svou četnost deště z téhož období mimo hodnocený rok (měřítko prvního plánu)"""
    from meritko import uspora
    return uspora(d, g)
def logit(D, y):
    b = np.zeros(D.shape[1])
    for _ in range(25):
        p = 1 / (1 + np.exp(-np.clip(D @ b, -30, 30))); k = np.linalg.solve((D * (p*(1-p))[:, None]).T @ D + 1e-6*np.eye(D.shape[1]), D.T @ (y - p)); b += k
        if np.abs(k).max() < 1e-6: break
    p = np.clip(1 / (1 + np.exp(-D @ b)), 1e-9, 1-1e-9); return -2 * np.sum(y*np.log(p) + (1-y)*np.log(1-p))
def informace(d, g):
    """totéž v logaritmické míře: procento nejistoty pravidla, které předpověď odstraní (oprava na dva parametry navíc)"""
    u = []
    for m, s in g.items():
        t, rok, X, O = d[m]; ok = ~np.isnan(O) & ~np.isnan(s); X, O, s = X[ok], O[ok], s[ok]
        a = logit(X, O); u.append(100 * (a - logit(np.column_stack([X, s == 1, s == 2]), O) - 2) / a)
    return np.mean(u)
def stejna_cetnost(d1, d2, g1, g2):
    """„déšť“ stejně často: z opatrných výroků se v ochotnějším období započte jen takový díl, aby se četnosti srovnaly"""
    r = []
    for m in g1:
        v = []
        for d, g in ((d1, g1), (d2, g2)):
            t, rok, X, O = d[m]; ok = ~np.isnan(O) & ~np.isnan(g[m]); v.append((X[ok], O[ok], g[m][ok]))
        q = min(np.mean(x[2] >= 1) for x in v); h = []
        for X, O, s in v:
            w = np.clip((q - np.mean(s == 2)) / max(np.mean(s == 1), 1e-9), 0, 1); p = (s == 2) + w * (s == 1); Si = np.linalg.pinv(X.T @ X / len(O)); Or = O - X @ (Si @ (X.T @ O / len(O)))
            h.append(body(p, X, Or, np.mean(Or**2), Si))
        r.append(h[1] - h[0])
    return float(np.mean(r))
