"""T3: smí se říct „nejvýš o 3 body“? Umělé předpovědi autorovým generátorem, se skutečnými podíly slov a úspěšností kolem 10 bodů."""
import sys, pathlib, json
K = pathlib.Path(sys.argv[1]); cast = int(sys.argv[2]); N_ = int(sys.argv[3]); sys.path.insert(0, str(K / "kod"))
import numpy as np, umela2 as U, sila2 as S
P1, P2 = np.array([.130, .247]), np.array([.209, .199]); s1, s2 = U.prahy(P1), U.prahy(P2); x = .10
def zcasti(z, o, r): g = U.prahy(np.array([P2[0]-x, P2[1]+x]))(z, o, r); i = (g == 2) & (r.random(len(z)) < x/(P2[1]+x)); g[i] = 1; return g
rng = np.random.default_rng(20261227 + cast); U.S1 = s1; a = np.array([.3, .5, .7, .9, 1.1, 1.4]); U.D0, U.Q0 = dict(U.D), dict(U.Q)
hod = {sv: [U.body_a(v, sv) for v in a] for sv in ("normální", "těžké konce", "šikmé")}
sc = [(jm, sv, sl, e) for e in (0, 4) for jm, sv, sl in (("běžný šum", "normální", s2), ("probably zčásti náhodné", "normální", zcasti), ("těžké konce", "těžké konce", s2), ("šikmý šum", "šikmé", s2))]
for jm, sv, sl, e in sc[cast::2]:
    a1, a2 = np.interp([10, 10 + e], hod[sv], a); v = []
    for _ in range(N_):
        S.losroku(1, rng); S.losroku(2, rng); g1, g2 = U.predpoved(1, a1, s1, rng, sv), U.predpoved(2, a2, sl, rng, sv); h, k, b = [U.hlavni(U.D[1], U.D[2], g1, g2, d) for d in ("mezi", 1, 2)]; v.append((h["rozdil"], 1.05*h["chyba"], k["rozdil"], b["rozdil"], 1.05*k["chyba"]))
    U.D.update(U.D0); U.Q.update(U.Q0); v = np.array(v); hor = v[:, 0] + S.T95*v[:, 1]; t = v[:, 2] - v[:, 3] >= 3
    print(f"{jm:25s} skutečně {e}: hlavní {v[:,0].mean():+.2f} ano/ne {v[:,2].mean():+.2f} bez výhrady {v[:,3].mean():+.2f} | horní mez pod skutečností {100*np.mean(hor < e):.1f} % | trojice jako naměřená {100*t.mean():.1f} %, v ní mez podstřelí {100*np.mean(hor[t] < e) if t.any() else float('nan'):.1f} % | horní mez do 3,05 a trojice {100*np.mean(t & (hor <= 3.05)):.1f} % | horní mez ano/ne pod skutečností {100*np.mean(v[:,2]+S.T95*v[:,4] < e):.1f} %", flush=True)
