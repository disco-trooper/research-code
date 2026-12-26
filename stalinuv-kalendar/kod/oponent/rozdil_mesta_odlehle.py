"""Test rozdílu městské minus odlehlé: falešné nálezy, síla a společná síla; jen umělá data a placebo 1945-90.
Data 1931-40 slouží jen k odhadu VAR(2) bez skutečných dnů volna."""
import csv
from prepocet import *
import prepocet as q0

sez = list(csv.DictReader(open(D / "seznam_stanic.csv")))
P = [r["id"] for r in sez if r["skupina"] == "prumyslova"]; O = [r["id"] for r in sez if r["skupina"] == "odlehla"]
X = np.column_stack([cti(s, Z, N, volno) for s in P + O]); assert np.isnan(X[volno]).all()
chybi = np.isnan(X); i = np.flatnonzero(volno); chybi[i] = chybi[i - 1]
A = odecti(X); A -= np.nanmean(A, 0); s = np.nanstd(A, 0); A /= s; m = A.shape[1]; q = 2
def C(L):
    u, w = A[:N - L] if L else A, A[L:]
    return (np.nan_to_num(w).T @ np.nan_to_num(u)) / (np.isfinite(w).T.astype(float) @ np.isfinite(u).astype(float))
c = [C(L) for L in range(q + 1)]
G = np.block([[c[0], c[1]], [c[1].T, c[0]]]); G = (G + G.T) / 2
F = np.hstack(c[1:]) @ np.linalg.inv(G + .02 * np.eye(m * q)); S = c[0] - F @ np.hstack(c[1:]).T
e, V = np.linalg.eigh((S + S.T) / 2); H = V @ np.diag(np.sqrt(np.maximum(e, 0)))
R = 1000; MM = kalendare(R + 1, range(6), True); MM[0] = pevny(0)
def simuluj():
    E = rng.standard_normal((N + 60, m)) @ H.T; Y = np.zeros((N + 60, m))
    for t in range(2, N + 60): Y[t] = F[:, :m] @ Y[t - 1] + F[:, m:] @ Y[t - 2] + E[t]
    return Y[60:] * s
def p(g): return (1 + (abs(g[1:]) >= abs(g[0])).sum()) / len(g)
nul, sil, oba, sd = [], [], [], []
for r in range(500):
    Y = simuluj(); Y[chybi] = np.nan
    B = odecti(Y); B[svatek] = np.nan; g = rozdil(B, MM); d = g[:, :28].mean(1) - g[:, 28:].mean(1)
    nul.append(p(d) <= .05); sd.append(d[1:].std())
    Y[:, :28] += .1 * MM[0][:, None]; B = odecti(Y); B[svatek] = np.nan
    g = rozdil(B, MM); a = g[:, :28].mean(1); d = a - g[:, 28:].mean(1)
    sil.append(p(d) <= .05); oba.append(p(d) <= .05 and p(a) <= .05)
print("VAR: rozdil falesne %.3f, chyba %.4f, sila 0,1 %.3f, mesta i rozdil soucasne %.3f (500 opakovani)" % tuple(map(np.mean, (nul, sd, sil, oba))))
od = date(1945, 1, 1); n2 = (date(1990, 12, 31) - od).days + 1
W = np.column_stack([cti(x, od, n2, None) for x in P + O]); f = []
for r in range(300):
    t = int(rng.integers(0, n2 - N)); B = odecti(W[t:t + N]); B[:, np.isfinite(B).mean(0) < .8] = np.nan
    u = np.isfinite(B).any(0); B[svatek] = np.nan; MM[0] = pevny(int(rng.integers(6)))
    g = rozdil(B[:, u], MM); k = u[:28].sum(); f.append(p(g[:, :k].mean(1) - g[:, k:].mean(1)) <= .05)
print("placebo: rozdil falesne %.3f (300 prekryvajicich se oken)" % np.mean(f))
