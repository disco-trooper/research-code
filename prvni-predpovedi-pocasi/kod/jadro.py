"""Výpočet společný ostrému běhu i umělým datům.
Měření: matice O[den, stanice] ve stupních (NaN = chybí nebo bezvětří); den 0 = D0. Předpovědi: řádky (den listu, kraj, střed, šířka)."""
import datetime as dt
import numpy as np
from vitr import KRAJE, STANICE
R = np.pi / 180; VAHY = np.arange(0, 1.01, .1); ROZSIRENI = 1.1; MIN_UCENI = 20
D0 = dt.date(1862, 1, 1).toordinal(); DNI = dt.date(1865, 4, 30).toordinal() + 3 - D0
DATA = [dt.date.fromordinal(D0 + i) for i in range(DNI)]; ROK = np.array([d.year for d in DATA]); MES = np.array([d.month for d in DATA]); TYDEN = (np.arange(DNI) + D0 - 1) // 7
IX = {k: np.array([STANICE.index(s) for s in v]) for k, v in KRAJE.items()}
RUZICE = np.arange(32) * 11.25


def uvnitr(st, w, o):
    """Podíl stanic uvnitř výseče, hranice se počítá dovnitř."""
    d = np.abs((o - np.asarray(st)[:, None] + 180) % 360 - 180); ok = ~np.isnan(o)
    return ((d <= np.asarray(w)[:, None] / 2 + 1e-6) & ok).sum(1) / np.maximum(ok.sum(1), 1)


def jednotky(u): return np.stack([np.cos(u * R), np.sin(u * R)], -1)


def stred(o):
    v = np.nansum(jednotky(o), -2); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def na_mriz(u, c):
    """Střed soupeře na mřížce FitzRoyovy výseče; jinak by hrany zachytily různý počet dílků růžice."""
    return c + np.round(((u - c + 180) % 360 - 180) / 22.5) * 22.5


def okno(y, mes, roky):
    """Měsíc a oba sousední kolem prostředního měsíce roku y jako dvojice (index roku, měsíc); co v datech není, chybí."""
    for p in (-1, 0, 1):
        a, m = divmod(mes - 1 + p, 12)
        if (i := y + a - roky[0]) in range(len(roky)): yield i, m + 1


class Obvykly:
    """Obvyklý vítr: střed výseče, který zachytí nejvíc měření stanic kraje v témže měsíci a obou sousedních mimo vynechané roky."""
    def __init__(self, O):
        self.roky = np.unique(ROK); self.C = np.zeros((len(self.roky), 13, O.shape[1], 32)); d, s = np.nonzero(~np.isnan(O))
        np.add.at(self.C, (np.searchsorted(self.roky, ROK[d]), MES[d], s, np.round(O[d, s] / 11.25).astype(int) % 32), 1); self.pam = {}
        self.UV = {}

    def __call__(self, k, mes, bez, w):
        q = (k, mes, bez, w)
        if q not in self.pam:
            h = sum(self.C[i, m][IX[k]].sum(0) for y in range(self.roky[0] - 1, self.roky[-1] + 2) if y not in bez for i, m in okno(y, mes, self.roky))      # i okna s prostředkem těsně mimo období (leden 1862)
            if h.sum() < MIN_UCENI: raise ValueError(f"obvyklý vítr: {k}, měsíc {mes}, bez {bez}: jen {h.sum():.0f} měření")
            if w not in self.UV: self.UV[w] = np.abs((RUZICE[None] - RUZICE[:, None] + 180) % 360 - 180) <= w / 2 + 1e-6
            s = self.UV[w] @ h; naj = RUZICE[s >= s.max() - 1e-9]; p = h @ jednotky(RUZICE)      # při rovnosti nejblíž průměrnému větru
            self.pam[q] = naj[np.argmax(np.round(jednotky(naj) @ p, 9))]
        return self.pam[q]


def vzory(den, k, O8, cil, posun):
    """Matice měření kraje: dnes v 8 a cíl za posun dní, doplněné NaN na stejnou délku."""
    m = max(map(len, IX.values())); a, b = np.full((len(den), m), np.nan), np.full((len(den), m), np.nan)
    for q in set(k): j = np.flatnonzero(k == q); a[np.ix_(j, range(len(IX[q])))] = O8[den[j]][:, IX[q]]; b[np.ix_(j, range(len(IX[q])))] = cil[den[j] + posun][:, IX[q]]
    return a, b


def pouzitelne(den, k, O8, cil, posun):
    a, b = vzory(den, k, O8, cil, posun); return ((~np.isnan(a)).sum(1) >= 2) & ((~np.isnan(b)).sum(1) >= 2)


def souperi(den, k, c, w, O8, cil, posun=1, dnes=None, zitra=None):
    """Podíly FitzRoye a tří soupeřů. Vše se učí jen z jiných let, než je rok předpovídaného dne. dnes a zitra jdou podstrčit (falešné testy)."""
    a, b = vzory(den, k, O8, cil, posun); a = a if dnes is None else dnes; b = b if zitra is None else zitra
    ob = Obvykly(cil); rok = ROK[den + 1]; mes = MES[den + 1]
    uo = np.array([ob(k[i], mes[i], (rok[i],), w[i]) for i in range(len(den))]); up, uu = stred(a), jednotky(uo); H = []
    for x in VAHY: v = x * up + (1 - x) * uu; H.append(uvnitr(na_mriz(np.arctan2(v[:, 1], v[:, 0]) / R, c), w, b))
    H = np.array(H); ko = np.zeros(len(den)); stk = np.zeros(len(den)); vaha = {}
    for r in np.unique(rok):
        i = rok == r; x = VAHY[int(np.argmax(H[:, ~i].mean(1)))] if (~i).any() else .5; vaha[int(r)] = round(float(x), 1); ko[i] = H[int(round(x * 10)), i]
        v = x * up[i] + (1 - x) * uu[i]; stk[i] = na_mriz(np.arctan2(v[:, 1], v[:, 0]) / R, c[i])
    return dict(fitzroy=uvnitr(c, w, b), setrvalost=H[-1], obvykly=H[0], kombinace=ko), dict(vaha=vaha, obvykly=uo, kombinace=stk)


def souhrn(x, den, nb=2000):
    """Průměr krajů v dni, pak dnů. Chyba: bootstrap po týdnech, rozšířená součinitelem 1,1; intervaly normální."""
    ud, ix = np.unique(den, return_inverse=True); d = np.bincount(ix, x) / np.bincount(ix); _, t = np.unique(TYDEN[ud], return_inverse=True)
    S, N = np.bincount(t, d), np.bincount(t); j = np.random.default_rng(1).integers(len(N), size=(nb, len(N))); se = 100 * ROZSIRENI * (S[j].sum(1) / N[j].sum(1)).std(); m = 100 * d.mean()
    return dict(d=m, se=se, ci95=[m - 1.96 * se, m + 1.96 * se], ci90=[m - 1.645 * se, m + 1.645 * se], prukazny=bool(abs(m) > 1.96 * se), dni=len(ud))


def zaver(s):
    z, (a, b) = np.sign(s["d"]), s["ci90"]
    if s["prukazny"]: return ("o málo " if (b <= 5 if z > 0 else a >= -5) else "") + ("lépe" if z > 0 else "hůř")
    return "prakticky stejně" if a >= -5 and b <= 5 else "nerozhodnuto"


def F1(den, k, c, w, O8, cil, r, opak=200):
    """Měření každého listu se otočí o vlastní násobek 22,5°. δ musí být 0."""
    v = [];
    for _ in range(opak):
        q = r.integers(16, size=DNI) * 22.5
        s, _x = souperi(den, k, c, w, (O8 + q[:, None]) % 360, (cil + q[:, None]) % 360); v.append(100 * (souhrn_prumer(s["fitzroy"] - s["kombinace"], den)))
    return float(np.mean(v))


def souhrn_prumer(x, den): _, i = np.unique(den, return_inverse=True); return (np.bincount(i, x) / np.bincount(i)).mean()


def F2(den, k, c, w, cil, r, opak=50, trida=Obvykly):
    """Předpověď proti skutečnosti z téhož měsíce jiného roku. Obvyklý vítr se neučí ani z roku předpovědi, ani z roku podstrčené skutečnosti."""
    ob = trida(cil); rok, mes = ROK[den + 1], MES[den + 1]; je = {q: (~np.isnan(cil[:, IX[q]])).sum(1) >= 2 for q in set(k)}; kan = {}; v = []
    for _ in range(opak):
        z = np.empty(len(den), int)
        for i in range(len(den)):
            q = (k[i], mes[i], rok[i])
            if q not in kan: kan[q] = np.flatnonzero(je[k[i]] & (MES == mes[i]) & (ROK != rok[i]))
            z[i] = r.choice(kan[q])
        _, b = vzory(z, k, cil, cil, 0); u = np.array([ob(k[i], mes[i], tuple(sorted((rok[i], ROK[z[i]]))), w[i]) for i in range(len(den))])
        v.append(100 * souhrn_prumer(uvnitr(c, w, b) - uvnitr(na_mriz(u, c), w, b), den))
    return float(np.mean(v))
