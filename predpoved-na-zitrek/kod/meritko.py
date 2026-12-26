"""Hlavní měřítko: o kolik procent stupeň předpovědi (0/1/2) zmenší průměrnou čtvercovou chybu jednoduchého pravidla.
Pravidlo zná měsíc a VČEREJŠÍ déšť ve městě a na čtyřech stanicích (předpověď vzniká ráno, dnešek se nesmí použít).
Obojí je lineární odhad nejmenšími čtverci (přímo zmenšuje Brierovu chybu), nastavený uvnitř období a zkoušený na vynechaném roce."""
import datetime as dt
import numpy as np
from stanice import rada, T0, N

MESTA = {"WAS": "USW00093725", "MD": "USW00013777", "NJ": "USW00013724", "EPA": "USW00013779",
         "ENY": "USW00094728", "WNY": "USC00301010", "VA": "USC00445121", "OH": "USC00331662"}
ST = {"Lyn": "USC00445121", "Har": "USC00363711", "Cle": "USC00331662", "Tol": "USC00338366", "Buf": "USC00301010",
      "Col": "USC00331778", "Was": "USW00093725", "Phi": "USW00013779", "Bin": "USC00304844"}
ZAPAD = {"WAS": "Lyn Har Cle Tol", "MD": "Lyn Har Cle Tol", "NJ": "Was Har Cle Tol", "EPA": "Was Har Cle Tol",
         "ENY": "Was Har Buf Cle", "WNY": "Cle Tol Col Bin", "VA": "Cle Tol Col Har", "OH": "Tol Col Buf Lyn"}
OBD = {1: (dt.date(1896, 1, 1), dt.date(1910, 12, 31)), 2: (dt.date(1926, 8, 1), dt.date(1941, 7, 31))}

def data():
    r = {i: rada(i) for i in {*MESTA.values(), *ST.values()}}
    dny = [T0 + dt.timedelta(i) for i in range(N)]
    mes = np.array([d.month - 1 for d in dny])
    # rok běží v 2. období od srpna, aby měl každý vynechaný díl celých 12 měsíců
    rok = np.array([d.year if d < dt.date(1911, 1, 1) else (d - dt.timedelta(212)).year for d in dny])
    out = {}
    for o, (a, b) in OBD.items():
        t = np.arange(max(1, (a - T0).days), min(N - 1, (b - T0).days + 1))
        for m, s in MESTA.items():
            X = np.column_stack([np.eye(12)[mes[t]]] + [np.nan_to_num(r[q][t-1], nan=np.nanmean(r[q])) for q in [s] + [ST[z] for z in ZAPAD[m].split()]])
            out[o, m] = (t, rok[t], X, r[s][t+1])
    return out

def chyby(X, y, rok, vaha=None):
    """čtvercová chyba každého dne z odhadu na ostatních letech"""
    e = np.empty(len(y)); G = X.T @ X; c = X.T @ y
    for r in np.unique(rok):
        k = rok == r
        b = np.linalg.lstsq(G - X[k].T @ X[k], c - X[k].T @ y[k], rcond=None)[0]
        e[k] = (np.clip(X[k] @ b, 0, 1) - y[k]) ** 2
    return e

def uspora(d, stupne):
    """průměr osmi oblastí stejnou vahou; stupne = {oblast: pole 0/1/2/nan pro dny t}"""
    u = []
    for m, g in stupne.items():
        t, rok, X, y = d[m]
        ok = ~np.isnan(y) & ~np.isnan(g)
        X, y, rok, g = X[ok], y[ok], rok[ok], g[ok]
        e0 = chyby(X, y, rok).mean()
        e1 = chyby(np.column_stack([X, g == 1, g == 2]), y, rok).mean()
        u.append(100 * (1 - e1 / e0))
    return np.mean(u)
