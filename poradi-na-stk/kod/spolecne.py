"""Pořadí prohlídek, předchůdci, riziko a odhad δ. Nic nepočítá samo od sebe."""
import numpy as np
import pandas as pd

ODSTUP = 60  # minut
KATEGORIE_M1 = ("M1", "M1G")


def serad(d):
    """Technické části se známým technikem, stanicí a časem, v pořadí technika; sloupec h = hodnotitelné auto."""
    d = d[d.ma_tech & d.technik.notna() & d.stanice.notna() & d.od.notna() & d.do.notna()].copy()
    d = d[(d.do >= d.od) & (d.od.dt.strftime("%Y-%m-%d") == d.den)]
    d = d.sort_values(["den", "technik", "od", "do"], kind="stable").reset_index(drop=True)
    reg = pd.to_datetime(d.registrace + "-01", errors="coerce")
    d["stari"] = (pd.to_datetime(d.den) - reg).dt.days / 365.25
    d["h"] = (d.druh.eq("Pravidelná") & d.rozsah.eq("Plný") & d.kategorie.isin(KATEGORIE_M1)
              & d.stari.between(0, 100) & d.najezd.between(1, 2_000_000)).to_numpy(bool)
    d["td"] = d.groupby(["den", "technik"], sort=False).ngroup()
    d["sd"] = d.groupby(["den", "stanice"], sort=False).ngroup()
    d["vozidlo"] = pd.factorize(d.znacka.fillna("?") + "|" + d.model.fillna("?"))[0]
    d["park"] = pd.factorize(d.vozidlo.astype(str) + "|" + d.registrace)[0]
    d["nalez"] = (d.zavad > 0).astype(float)
    return d


def _sekundy(s):
    return (s - pd.Timestamp("2000-01-01")).dt.total_seconds().to_numpy(np.int64)


def sousede(d, dopredu=False):
    """Řádek vlastního a kolegova předchozího (nebo příštího) auta, −1 když není; bez omezení odstupu."""
    n, td, sd = len(d), d.td.to_numpy(), d.sd.to_numpy()
    od, do, tech = _sekundy(d.od), _sekundy(d.do), d.technik.to_numpy(np.int64)
    i = np.arange(n)
    j = i + (1 if dopredu else -1)
    ok = (j >= 0) & (j < n)
    jj = np.where(ok, j, 0)
    ok &= (td[jj] == td) & (sd[jj] == sd) & ((od[jj] >= do) if dopredu else (do[jj] <= od))
    vlastni = np.where(ok, jj, -1)
    # kolega: v rámci stanice a dne poslední dokončená před začátkem / první zahájená po konci
    VEL = 10**10
    cas = od if dopredu else do
    poradi = np.lexsort((i, cas, sd))
    klic = sd[poradi].astype(np.int64) * VEL + cas[poradi]
    if dopredu:
        k = np.searchsorted(klic, sd.astype(np.int64) * VEL + do, side="left")
    else:
        k = np.searchsorted(klic, sd.astype(np.int64) * VEL + od, side="right") - 1
    kolega = np.full(n, -1)
    zije = np.ones(n, bool)
    while zije.any():
        zije &= (k >= 0) & (k < n)
        c = poradi[np.where(zije, k, 0)]
        zije &= sd[c] == sd
        hotovo = zije & (tech[c] != tech)
        kolega[hotovo] = c[hotovo]
        zije &= ~hotovo
        k = k + (1 if dopredu else -1) * zije
    return vlastni, kolega


def vyber(d, a, b, dopredu=False, odstup=ODSTUP, bez_modelu=False):
    """Hodnocená auta s oběma platnými sousedy podle plánu (maska)."""
    od, do = _sekundy(d.od), _sekundy(d.do)
    h, auto = d.h.to_numpy(), d.auto.fillna(-1).to_numpy(np.int64)
    stejny = d.vozidlo.to_numpy() if bez_modelu else d.park.to_numpy()
    m = h & (a >= 0) & (b >= 0)
    for s in (a, b):
        pauza = (od[s] - do) if dopredu else (od - do[s])
        m &= h[s] & (pauza <= odstup * 60) & (auto[s] != auto) & (stejny[s] != stejny)
    return m


def riziko(uc, d):
    """Pravděpodobnost nálezu ze stáří, nájezdu a paliva (z) a přídavek podle značky a modelu (m).

    Učí se jen na hodnotitelných autech z oddělených dnů `uc`.
    """
    from sklearn.ensemble import HistGradientBoostingClassifier
    uc = uc[uc.h]
    paliva = sorted(uc.palivo.fillna("?").unique())

    def x(t):
        p = t.palivo.fillna("?").map({v: i for i, v in enumerate(paliva)}).fillna(0)
        return np.column_stack([t.stari, t.najezd, p])

    g = HistGradientBoostingClassifier(max_iter=150, learning_rate=0.06, max_leaf_nodes=24,
                                       min_samples_leaf=200, categorical_features=[2], random_state=1)
    g.fit(x(uc), uc.nalez)
    # přídavek podle značky a modelu se počítá ze zbytků mimo vlastní polovinu, aby se nenafoukl
    zb = np.empty(len(uc))
    pul = np.random.default_rng(1).integers(0, 2, len(uc))
    for q in (0, 1):
        gq = HistGradientBoostingClassifier(**g.get_params()).fit(x(uc)[pul != q], uc.nalez[pul != q])
        zb[pul == q] = uc.nalez[pul == q] - gq.predict_proba(x(uc)[pul == q])[:, 1]
    t = pd.DataFrame({"zn": uc.znacka.fillna("?").to_numpy(), "mo": uc.model.fillna("?").to_numpy(), "e": zb})
    zn = t.groupby("zn").e.agg(["sum", "size"])
    zn = zn["sum"] / (zn["size"] + 100)
    t["e2"] = t.e - t.zn.map(zn)
    mo = t.groupby(["zn", "mo"]).e2.agg(["sum", "size"])
    mo = mo["sum"] / (mo["size"] + 100)
    klic = pd.MultiIndex.from_arrays([d.znacka.fillna("?"), d.model.fillna("?")])
    m = d.znacka.fillna("?").map(zn).fillna(0).to_numpy(float) + mo.reindex(klic).fillna(0).to_numpy()
    z = np.full(len(d), np.nan)
    ok = d.h.to_numpy()
    z[ok] = g.predict_proba(x(d[ok]))[:, 1]
    return z, m


def kontroly(f, z, m=None):
    """Sloupce kontrol: 20 tříd vlastního rizika, palivo, půlhodina, případně riziko podle značky."""
    hrany = np.unique(np.quantile(z, np.linspace(0, 1, 21)[1:-1]))
    pul = (f.od.dt.hour * 2 + f.od.dt.minute // 30).clip(12, 36)
    bloky = [pd.get_dummies(np.searchsorted(hrany, z)), pd.get_dummies(f.palivo.fillna("?").to_numpy()),
             pd.get_dummies(pul.to_numpy())]
    w = np.column_stack([b.to_numpy(float)[:, 1:] for b in bloky])
    w = w[:, w.sum(0) >= 50]
    return np.column_stack([w, z] + ([m] if m is not None else []))


class Odhad:
    """Pevné efekty technik × den + kontroly; obě předchozí auta zároveň, nástroj = jejich riziko.

    `d` je nález a `z` riziko předchozích aut, dva sloupce (vlastní, kolega). Vše se zadává výslovně,
    takže zkouška může předat zakryté hodnoty.
    """

    def __init__(self, td, shluk, w):
        self.td = np.unique(td, return_inverse=True)[1]
        self.n = np.bincount(self.td)
        self.shluk = np.unique(shluk, return_inverse=True)[1]
        self.w = self.stred(w)
        self.q = np.linalg.pinv(self.w.T @ self.w, hermitian=True)

    def stred(self, x):
        x = np.asarray(x, float)
        x = x[:, None] if x.ndim == 1 else x
        s = np.column_stack([np.bincount(self.td, x[:, k]) for k in range(x.shape[1])]) / self.n[:, None]
        return x - s[self.td]

    def ocisti(self, x):
        x = self.stred(x)
        return x - self.w @ (self.q @ (self.w.T @ x))

    def spocti(self, y, d, z, zt=None):
        """Vrátí δ, chybu, vliv vlastního, vliv kolegy (jednotky y)."""
        zt = self.ocisti(z) if zt is None else zt
        yt, dt = self.ocisti(y)[:, 0], self.ocisti(d)
        a = np.linalg.inv(zt.T @ dt)
        beta = a @ (zt.T @ yt)
        e = yt - dt @ beta
        s = np.column_stack([np.bincount(self.shluk, zt[:, k] * e) for k in (0, 1)])
        g = len(s)
        v = a @ (s.T @ s) @ a.T * g / (g - 1)
        c = np.array([1.0, -1.0])
        return float(c @ beta), float(np.sqrt(c @ v @ c)), float(beta[0]), float(beta[1])


def zaver(delta, chyba, stupne, mez=0.5):
    """Tabulka závěrů z plánu."""
    from scipy import stats
    p = 2 * stats.t.sf(abs(delta / chyba), stupne)
    t90 = stats.t.ppf(0.95, stupne)
    lo, hi = delta - t90 * chyba, delta + t90 * chyba
    uvnitr = -mez < lo and hi < mez
    if p <= 0.05:
        text = "vliv existuje, ale je zanedbatelný" if uvnitr else "předchozí auto téhož technika mění nález"
    else:
        text = "vliv je zanedbatelný" if uvnitr else "nerozhodnuto"
    return {"delta": delta, "chyba": chyba, "p": float(p), "int90": [lo, hi], "zaver": text}
