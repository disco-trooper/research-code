"""Umělé světy se známým S. Skutečné minulé a příští období téže položky se nikde nespojí:
každé období dostane tempa a roční průběhy jiných, náhodně vylosovaných položek."""
import numpy as np
import jadro as j

STALE_ZBYTEK = .25    # i při S = 1 se aspoň čtvrtina rozptylu tempa mění náhodně


class Vzor:
    """rozložení temp a ročních průběhů jedné sady, každé období zvlášť"""
    def __init__(self, s, rng):
        self.s, self.maska = s, ~np.isnan(s.L[0])
        T = j.tempa(s.L, s.roky, j.obdobi(s.hranice))
        k = self.maska.sum(0)
        self.T0 = [s.roky.index(h) for h in s.hranice]
        self.vc = np.array([j.slozky(t[None], t[None])[1].mean() for t in T])
        self.vn = np.array([np.nanvar(t) for t in T]) - self.vc
        c = np.nanmean(T, axis=1); c -= c.mean(1, keepdims=True)
        self.c = c * np.sqrt(self.vc / (c ** 2).mean(1))[:, None]
        self.r = (T - np.nanmean(T, axis=1, keepdims=True)) * np.sqrt(k / (k - 1))
        self.mosty, self.roc = [], []
        X = s.L - np.nanmean(s.L, axis=2, keepdims=True)
        for p, (a, b) in enumerate(zip(self.T0, self.T0[1:])):
            q = np.linspace(0, 1, b - a + 1)[:, None, None]
            M = X[a:b + 1] - (1 - q) * X[a] - q * X[b]
            for i in range(M.shape[2]):
                ma = np.where(self.maska[:, i])[0]
                for g in np.where(~self.maska[:, i])[0]:
                    M[:, g, i] = M[:, rng.choice(ma), i]
            self.mosty.append(M)
            g, n = j.rocni_vykyvy(s, s.hranice[p], s.hranice[p + 1])
            v, rho = j.ar1(g, n)
            d = np.diff(X[a:b + 1], axis=0) * 100
            self.roc.append((v, rho, max(np.nanvar(d - d.mean(0)) * n / (n - 1) - v, .01)))
        self.jm, self.ix = np.unique(s.skupiny, return_inverse=True)
        self.bloky = [np.where(self.ix == g)[0] for g in range(len(self.jm))]
        self.poradi = np.concatenate(self.bloky)

    def los(self, rng):
        p = np.empty(len(self.poradi), int)
        p[self.poradi] = np.roll(np.concatenate([self.bloky[b] for b in rng.permutation(len(self.bloky))]), rng.integers(len(p)))
        return p

    def slep(self, S, nove, r, mosty):
        L = np.empty_like(self.s.L); L[0] = 0.; x = 0.
        for p, (a, b) in enumerate(zip(self.T0, self.T0[1:])):
            x = nove[p] if p == 0 else S * x + np.sqrt(max(1 - S * S, STALE_ZBYTEK)) * nove[p]
            L[a:b + 1] = L[a] + np.arange(b - a + 1)[:, None, None] * (x + r[p]) / 100 + mosty[p]
        L[:, ~self.maska] = np.nan
        return self.s._replace(L=L)

    def skutecne_tvary(self, S, rng):
        nove, r, mosty = [], [], []
        for p in range(len(self.c)):
            d = self.los(rng)
            nove.append(self.c[p, d])
            q = np.zeros_like(self.r[p])
            for g, m in enumerate(self.maska):
                q[g, m] = rng.permutation(self.r[p, g, m])
            r.append(q); mosty.append(self.mosty[p][:, :, d])
        return self.slep(S, nove, r, mosty)

    def hladky(self, S, rng, otresy, posun):
        n, g = len(self.ix), len(self.maska)
        nove, r, mosty = [], [], []
        for p in range(len(self.c)):
            sk = np.array([otresy[p + posun][s] for s in self.jm])[self.ix]
            nove.append(np.sqrt(self.vc[p] / 2) * (sk + rng.normal(size=n)))
            r.append(np.sqrt(self.vn[p]) * rng.normal(size=(g, n)))
            let = self.T0[p + 1] - self.T0[p]
            v, rho, w = self.roc[p]
            u = rng.normal(size=(let, n)) * np.sqrt(v)
            for t in range(1, let):
                u[t] = rho * u[t - 1] + np.sqrt(1 - rho * rho) * u[t]
            h = np.concatenate([np.zeros((1, g, n)), np.cumsum(u[:, None] + np.sqrt(w) * rng.normal(size=(let, g, n)), axis=0)]) / 100
            mosty.append(h - np.linspace(0, 1, let + 1)[:, None, None] * h[-1])
        return self.slep(S, nove, r, mosty)


def svet(vzory, druh, S, rng):
    if druh == "skutečné tvary":
        return [v.skutecne_tvary(S, rng) for v in vzory]
    jm = sorted(set().union(*(v.jm for v in vzory)))
    otresy = [dict(zip(jm, rng.normal(size=len(jm)))) for _ in range(3)]
    return [vzory[0].hladky(S, rng, otresy, 0), vzory[1].hladky(S, rng, otresy, 1)]
