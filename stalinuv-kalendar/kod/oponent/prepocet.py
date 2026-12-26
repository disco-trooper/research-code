"""Oponentský nezávislý přepočet (nepoužívá kód zkoušky).
Skutečné dny volna 1931-40 se mažou hned v načítání. Vypisují se jen směrodatné odchylky a podíly, nikdy kontrast
konkrétního kalendáře ani hodnoty podle dne. Umělá data: VAR(3) odhadnutý z neskrytých dnů + placebo z let 1945-90
s náhodným posunem začátku (šestidenní týden tehdy neexistoval)."""
import csv, sys, json, collections
from datetime import date, timedelta
from pathlib import Path
import numpy as np

D = Path.home() / "Documents/Personal/vyzkum/stalinuv-kalendar/data"
Z, N = date(1931, 12, 1), (date(1940, 6, 26) - date(1931, 12, 1)).days + 1
dny = [Z + timedelta(i) for i in range(N)]
den = np.array([d.day for d in dny]); mes = np.array([d.month for d in dny]); rok = np.array([d.year for d in dny])
poradi = (rok - 1931) * 12 + mes - 12
volno = ((den % 6 == 0) & (den <= 30)) | ((mes == 3) & (den == 1))
svatek = (den == 31) | ((mes == 1) & (den == 22)) | ((mes == 5) & (den <= 2)) | ((mes == 11) & np.isin(den, (7, 8))) | ((mes == 12) & (den == 5) & (rok >= 1936))
rng = np.random.default_rng(20261224)
vlajky, zdroje = collections.Counter(), collections.Counter()


def cti(sid, od, n, maz):
    x = {"TMAX": np.full(n, np.nan), "TMIN": np.full(n, np.nan)}
    with open(D / "dly" / f"{sid}.dly") as f:
        for r in f:
            e = r[17:21]
            if e not in x: continue
            p = (date(int(r[11:15]), int(r[15:17]), 1) - od).days
            if p < -31 or p >= n: continue
            for d in range(31):
                h = r[21 + 8 * d:29 + 8 * d]; i = p + d
                if not 0 <= i < n or h[:5] == "-9999": continue
                if maz is not None and maz[i]: continue
                if maz is not None: vlajky[h[6]] += 1; zdroje[h[7]] += 1
                if h[6] == " ": x[e][i] = int(h[:5]) / 10
    return x["TMAX"] - x["TMIN"]


def odecti(X, minimum=15):
    """31denní průměr přes kumulativní součty"""
    ok = np.isfinite(X); c = np.vstack([np.zeros((1, X.shape[1])), np.cumsum(np.where(ok, X, 0), 0)])
    k = np.vstack([np.zeros((1, X.shape[1])), np.cumsum(ok, 0)])
    a, b = np.maximum(np.arange(len(X)) - 15, 0), np.minimum(np.arange(len(X)) + 16, len(X))
    n = k[b] - k[a]
    return np.where(ok & (n >= minimum), X - (c[b] - c[a]) / np.maximum(n, 1), np.nan)


def kalendare(R, posuny, brezen=False):
    """posun k: volno ve dnech 6-k..30-k; volitelně 30. den února -> 1. březen při k=0"""
    k = rng.choice(posuny, size=(R, poradi.max() + 1))
    M = np.zeros((R, N))
    for j in range(poradi.max() + 1):
        t = np.flatnonzero(poradi == j)
        for p in posuny:
            M[np.ix_(k[:, j] == p, t[np.isin(den[t], np.arange(6, 31, 6) - p)])] = 1
        if brezen and mes[t[0]] == 3 and den[t[0]] == 1 and j:
            M[:, t[0]] = np.where(k[:, j - 1] == 0, 1, M[:, t[0]])
    return M


def rozdil(A, M):
    ok = np.isfinite(A).astype(float); X = np.nan_to_num(A)
    a, n = M @ X, M @ ok
    return a / n - (X.sum(0) - a) / (ok.sum(0) - n)


def par(sd, B, M, k):  # p-hodnota pseudoskutečného kalendáře (řádek 0) proti ostatním
    g = rozdil(B, M).mean(1)
    return (1 + (abs(g[1:]) >= abs(g[0])).sum()) / len(g), abs(g[0]) > 1.96 * g[1:].std()


def pevny(p):
    m = ((den % 6 == (6 - p) % 6) & (den <= 30 - p)).astype(float)
    if p == 0: m[(mes == 3) & (den == 1)] = 1
    return m


if __name__ == "__main__":
    sez = list(csv.DictReader(open(D / "seznam_stanic.csv")))
    P = [r["id"] for r in sez if r["skupina"] == "prumyslova"]; O = [r["id"] for r in sez if r["skupina"] == "odlehla"]
    XP = np.column_stack([cti(s, Z, N, volno) for s in P])
    print("mesta: QFLAG", dict(vlajky), "SFLAG", dict(zdroje)); vlajky.clear(); zdroje.clear()
    XO = np.column_stack([cti(s, Z, N, volno) for s in O])
    print("odlehle: QFLAG", dict(vlajky), "SFLAG", dict(zdroje))
    assert np.isnan(XP[volno]).all() and np.isnan(XO[volno]).all()
    M = kalendare(5000, [1, 2, 3, 4, 5]); M[:, volno] = 0
    AP, AO = odecti(XP), odecti(XO); AP[svatek] = AO[svatek] = np.nan
    gP, gO = rozdil(AP, M).mean(1), rozdil(AO, M).mean(1)
    sd = gP.std()
    print("1) chyba mesta %.4f odlehle %.4f rozdil %.4f korelace %.2f" % (sd, gO.std(), (gP - gO).std(), np.corrcoef(gP, gO)[0, 1]))
    v = []
    for i in range(300):
        B = odecti(XP + .1 * M[i][:, None]); B[svatek] = np.nan
        v.append(rozdil(B, M[i:i + 1]).mean())
    v = np.array(v)
    print("   vlozeno 0,1: prumer prirustku %.4f, prukaznych %.3f" % ((v - gP[:300]).mean(), (abs(v) > 1.96 * sd).mean()))

    # 3) volnost voleb: kolik falešných nálezů, když se vybere z několika obhajitelných variant (náhodné kalendáře)
    var = {"plan": gP}
    var["prumer mesta po dnech"] = rozdil(np.nanmean(np.where(np.isfinite(AP), AP, np.nan), 1)[:, None], M)[:, 0]
    w = 1 / np.nanvar(AP, 0); var["vahy 1/rozptyl"] = rozdil(AP, M) @ w / w.sum()
    ph = np.isfinite(XP).mean(0) > np.median(np.isfinite(XP).mean(0)); var["jen uplnejsi stanice"] = rozdil(AP[:, ph], M).mean(1)
    var["median stanic"] = np.median(rozdil(AP, M), 1)
    T = np.nanmedian(abs(AP), 0) * 1.4826 * 3; var["oriznuti 3 sigma"] = rozdil(np.clip(AP, -T, T), M).mean(1)
    var["mesta minus odlehle"] = gP - gO
    zas = np.array([abs(x) > 1.96 * x.std() for x in var.values()])
    for (k, x), z in zip(var.items(), zas): print("3) %-24s sd %.4f, korelace s planem %.2f" % (k, x.std(), np.corrcoef(x, gP)[0, 1]))
    print("   aspon jedna varianta 'prukazna': %.3f; bez rozdilu mest a odlehlych %.3f" % (zas.any(0).mean(), zas[:-1].any(0).mean()))

    # 2) umělá data: VAR(3) z neskrytých dnů (kovariance z dostupných dvojic)
    A = np.hstack([odecti(XP), odecti(XO)[:, rng.choice(len(O), 20, False)]]); A -= np.nanmean(A, 0); s = np.nanstd(A, 0); A /= s
    m = A.shape[1]; q = 3
    def C(L):
        u, w = A[:N - L] if L else A, A[L:]
        a, b = np.isfinite(u).astype(float), np.isfinite(w).astype(float)
        return (np.nan_to_num(w).T @ np.nan_to_num(u)) / (b.T @ a)          # E x_t x_{t-L}'
    c = [C(L) for L in range(q + 1)]
    G = np.block([[c[j - i] if j >= i else c[i - j].T for j in range(q)] for i in range(q)])
    G = (G + G.T) / 2; e, V = np.linalg.eigh(G); G = V @ np.diag(np.maximum(e, 1e-3)) @ V.T
    F = np.hstack(c[1:]) @ np.linalg.inv(G); S = c[0] - F @ np.hstack(c[1:]).T
    e, V = np.linalg.eigh((S + S.T) / 2); H = V @ np.diag(np.sqrt(np.maximum(e, 0)))
    komp = np.zeros((m * q, m * q)); komp[:m] = F; komp[m:, :-m] = np.eye(m * (q - 1))
    print("2) VAR: nejvetsi vlastni cislo %.2f" % abs(np.linalg.eigvals(komp)).max())
    def simuluj():
        E = rng.standard_normal((N + 100, m)) @ H.T; Y = np.zeros((N + 100, m)); st = np.zeros(m * q)
        for t in range(N + 100): Y[t] = F @ st + E[t]; st = np.concatenate([Y[t], st[:-m]])
        return Y[100:] * s
    # vzor chybějících dnů: skutečný mimo dny volna, na dny volna se přenese ze dne předchozího
    chybi = np.isnan(XP); i = np.flatnonzero(volno); chybi[i] = chybi[i - 1]
    Y = simuluj(); lag = lambda X: [round(float(np.nanmean([np.corrcoef(X[:-L, j][o := np.isfinite(X[:-L, j]) & np.isfinite(X[L:, j])], X[L:, j][o])[0, 1] for j in range(28)])), 3) for L in (1, 2, 5, 6, 7)]
    print("   autokorelace lag 1,2,5,6,7: data", lag(AP), "umela", lag(odecti(Y[:, :28])))
    REP, R = 1500, 1000
    MM = kalendare(R + 1, [0, 1, 2, 3, 4, 5], True); p1, z1, cov, sds, pw = [], [], [], [], []
    for r in range(REP):
        X = simuluj()[:, :28]; X[chybi] = np.nan; B = odecti(X); B[svatek] = np.nan
        MM[0] = pevny(0); g = rozdil(B, MM).mean(1); n = abs(g[1:])
        p1.append((1 + (n >= abs(g[0])).sum()) / (R + 1)); z1.append(abs(g[0]) > 1.96 * g[1:].std()); sds.append(g[1:].std())
        X2 = X + .1 * MM[0][:, None]; B = odecti(X2); B[svatek] = np.nan
        g = rozdil(B, MM).mean(1); pw.append((1 + (abs(g[1:]) >= abs(g[0])).sum()) / (R + 1) <= .05)
        cov.append(abs(g[0] - .1) <= np.quantile(abs(g[1:]), .95))
    p1 = np.array(p1)
    print("   VAR, %d opakovani: falesne nalezy p<=.05 %.4f, p<=.01 %.4f, pravidlo 1.96sd %.4f; chyba se vsemi dny %.4f; sila 0,1 %.3f; pokryti 95%% intervalu %.3f" % (REP, (p1 <= .05).mean(), (p1 <= .01).mean(), np.mean(z1), np.mean(sds), np.mean(pw), np.mean(cov)))

    # placebo 1945-90, začátek náhodný: kalendář není svázán s dnem v měsíci
    od = date(1945, 1, 1); n2 = (date(1990, 12, 31) - od).days + 1
    W = np.column_stack([cti(s_, od, n2, None) for s_ in P]); pp, sp, ns = [], [], []
    for r in range(600):
        t = int(rng.integers(0, n2 - N)); X = W[t:t + N]; u = np.isfinite(X).mean(0) >= .8
        if u.sum() < 15: continue
        B = odecti(X[:, u]); B[svatek] = np.nan; MM[0] = pevny(int(rng.integers(6)))
        g = rozdil(B, MM).mean(1); pp.append((1 + (abs(g[1:]) >= abs(g[0])).sum()) / (R + 1)); sp.append(g[1:].std()); ns.append(u.sum())
    print("   placebo 1945-90, %d oken (prekryvaji se): falesne nalezy p<=.05 %.3f; chyba %.4f; stanic %d-%d" % (len(pp), np.mean(np.array(pp) <= .05), np.mean(sp), min(ns), max(ns)))
