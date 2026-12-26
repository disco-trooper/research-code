"""Společné funkce: načtení dat, objektivní ukazatele, předpověď, test střídání."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
import csv, datetime as dt, hashlib, html, json, re, unicodedata
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
SEMINKO = 20261224
FIPS = dict(zip("AL AZ AR CA CO CT DE FL GA ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY "
                "NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split(),
                "01 04 05 06 08 09 10 12 13 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 "
                "37 38 39 40 41 42 44 45 46 47 48 49 50 51 53 54 55 56".split()))
# klimatické regiony NOAA v pořadí kódů 101–109 a přibližná zeměpisná šířka
REGIONY = [("CT DE ME MD MA NH NJ NY PA RI VT", 42.5), ("IA MI MN WI", 44.5),
           ("IL IN KY MO OH TN WV", 38.5), ("AL FL GA NC SC VA", 33.5), ("MT NE ND SD WY", 44.5),
           ("AR KS LA MS OK TX", 33.5), ("AZ CO NM UT", 36.5), ("ID OR WA", 45.0), ("CA NV", 38.0)]
NR = len(REGIONY)


# ---------- jména ----------
def klic_jmena(s):
    """Příjmení malými písmeny bez diakritiky, titulů a přípon."""
    s = unicodedata.normalize("NFKD", html.unescape(s)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(dr|jr|sr|ph\.?d)\b\.?", " ", s.split(",")[0])
    slova = re.findall(r"[a-z'-]+", s)
    return slova[-1] if slova else ""


def rozdel_jmena(s):
    return [x for x in re.split(r"\s+and\s+|[/&;]|,\s*(?=[A-Z][a-z]+\s+[A-Z])", html.unescape(s)) if x.strip()]


def nacti_jmena(surova=False):
    """{úterý: [autoři v uvedeném pořadí]}; chybějící souhrn nebo jméno = []."""
    out = {}
    for p in sorted((DATA / "souhrny").glob("*.xml")):
        d = dt.datetime.strptime(p.stem, "%Y%m%d").date()
        t = p.read_bytes().decode("utf-8", "replace")
        jm = []
        for blok in re.findall(r"<author>(.*?)</author>", t, re.S):
            for n in re.findall(r"<name>(.*?)</name>", blok, re.S):
                for x in rozdel_jmena(n):
                    k = x.strip() if surova else klic_jmena(x)
                    if k and k not in jm and x.strip().lower() != "staff":  # „Staff“ není jméno
                        jm.append(k)
        out[d] = jm
    return out


def nacti_podpisy():
    """{týden: množina příjmení v podpisu mapy}; prázdná = bez podpisu nebo nečitelný. Jen stažené týdny."""
    znama = {x for j in nacti_jmena().values() for x in j}
    out = {}
    for k, radky in json.loads((DATA / "podpisy.json").read_text()).items():
        text = unicodedata.normalize("NFKD", " ".join(radky or [])).encode("ascii", "ignore").decode().lower()
        out[dt.datetime.strptime(k, "%Y%m%d").date()] = set(re.findall(r"[a-z'-]+", text)) & znama
    return out


def nacti_autory(tydny):
    """Příjmení autora pro každý týden podle plánu 2, None = neznámý. Jediný podpis na mapě;
    kde podpis stažený není, jediné jméno v souhrnu."""
    jmena, podpisy = nacti_jmena(), nacti_podpisy()
    out = []
    for d in tydny:
        if d in podpisy:
            out.append(next(iter(podpisy[d])) if len(podpisy[d]) == 1 else None)
        else:
            j = jmena.get(d, [])
            assert len(j) < 2, f"chybí podpis {d}"
            out.append(j[0] if j else None)
    return out


def kody(autori):
    """Zamíchané kódy autorů, −1 = neznámý; a počet autorů."""
    vse = sorted(set(autori) - {None}, key=lambda x: hashlib.sha256(f"{SEMINKO}{x}".encode()).hexdigest())
    kod = {x: i for i, x in enumerate(vse)}
    return np.array([kod.get(a, -1) for a in autori]), len(vse)


try:
    import numpy as np
    from numba import njit
except ImportError:  # stahování vystačí se standardní knihovnou
    np = None
    njit = lambda **k: (lambda f: f)


# ---------- mapa ----------
def nacti_mapu(tydny):
    """Pole [týden, region, D0..D4] kumulativních procent plochy; NaN = chybí."""
    ix = {f"{d:%Y%m%d}": i for i, d in enumerate(tydny)}
    out = np.full((len(tydny), NR, 5), np.nan)
    for r, (staty, _) in enumerate(REGIONY):
        plocha, celkem = np.zeros((len(tydny), 5)), np.zeros(len(tydny))
        pocet = np.zeros(len(tydny), int)
        for s in staty.split():
            with open(DATA / "mapa" / f"{FIPS[s]}.csv", newline="", encoding="utf-8-sig") as f:
                for z in csv.DictReader(f):
                    i = ix.get(z["MapDate"])
                    if i is None:
                        continue
                    h = [float(z[k].replace(",", "")) for k in ("None", "D0", "D1", "D2", "D3", "D4")]
                    plocha[i] += h[1:]
                    celkem[i] += h[0] + h[1]
                    pocet[i] += 1
        ok = pocet == len(staty.split())
        out[ok, r] = 100 * plocha[ok] / celkem[ok, None]
    return out


# ---------- počasí ----------
def nacti_pocasi():
    """Denní srážky (mm) a teplota (°C) [den, region] od 1. 1. 1990."""
    dny, P, T = [], [], []
    for r in range(1990, 2027):
        for m in range(1, 13):
            if (r, m) > (2026, 11):
                break
            n = ((dt.date(r + m // 12, m % 12 + 1, 1)) - dt.date(r, m, 1)).days
            for v, cil in (("prcp", P), ("tavg", T)):
                with open(DATA / "pocasi" / f"{v}-{r}{m:02d}.csv") as f:
                    zz = {z[1].strip(): [float(x) for x in z[6:6 + n]] for z in csv.reader(f)}
                a = np.array([zz[str(101 + k)] for k in range(NR)]).T
                assert a.shape == (n, NR) and (a > -90).all(), (r, m, v)
                cil.append(a)
            dny += [dt.date(r, m, 1) + dt.timedelta(k) for k in range(n)]
    return dny, np.vstack(P), np.vstack(T)


def _okno(x, n):
    c = np.vstack([np.zeros(x.shape[1]), np.cumsum(x, 0)])
    out = np.full(x.shape, np.nan)
    out[n - 1:] = c[n:] - c[:-n]
    return out


def _harm(doy, k=3):
    w = 2 * np.pi * doy / 365.25
    return np.column_stack([np.ones(len(doy))] + [f(i * w) for i in range(1, k + 1) for f in (np.sin, np.cos)])


def _anomalie(x, doy):
    """Odchylka od normálu roční doby v násobcích sezonní směrodatné odchylky."""
    H = _harm(doy)
    ok = ~np.isnan(x[:, 0])
    r = x - H @ np.linalg.lstsq(H[ok], x[ok], rcond=None)[0]
    v = H @ np.linalg.lstsq(H[ok], r[ok] ** 2, rcond=None)[0]
    return r / np.sqrt(np.maximum(v, 0.2 * np.nanmean(r ** 2, 0)))


def ukazatele(tydny):
    """Objektivní ukazatele ke každému úterý: {název: [týden, region]}."""
    dny, P, T = nacti_pocasi()
    doy = np.array([d.timetuple().tm_yday for d in dny])
    sirka = np.radians([s for _, s in REGIONY])
    dekl = 0.409 * np.sin(2 * np.pi * doy / 365 - 1.39)
    ws = np.arccos(-np.tan(sirka)[None] * np.tan(dekl)[:, None])
    den = 24 / np.pi * ws
    es = 0.6108 * np.exp(17.27 * T / (T + 237.3))
    pet = 29.8 * den * es / (T + 273.2)  # Hamon, mm/den
    zas, zasoba = np.full(NR, 100.0), np.empty_like(P)
    for i in range(len(P)):  # jedna nádrž 150 mm
        zas = np.clip(zas + P[i] - pet[i] * zas / 150, 0, 150)
        zasoba[i] = zas
    ix = {d: i for i, d in enumerate(dny)}
    radky = np.array([ix[d] for d in tydny])
    out = {}
    for n in (1, 2, 4, 13, 26, 52):
        out[f"bilance{n}"] = _anomalie(_okno(P - pet, 7 * n), doy)[radky]
    for n in (1, 4, 13):
        out[f"teplota{n}"] = _anomalie(_okno(T, 7 * n), doy)[radky]
    out["zasoba"] = _anomalie(zasoba, doy)[radky]
    return out


# ---------- předpověď ----------
def priznaky(tydny, uk, mapa, r):
    """Příznaky pro změnu mapy regionu r; autor mezi nimi není."""
    dsci = mapa[:, r].sum(1)
    pred = np.vstack([np.full((1, 5), np.nan), mapa[:-1, r]])
    zm = np.diff(dsci, prepend=np.nan)
    U = np.column_stack([uk[k][:, r] for k in uk])
    dU = np.diff(U, axis=0, prepend=np.nan)
    lag = lambda x, k: np.concatenate([np.full(k, np.nan), x[:-k]])
    d1 = pred.sum(1)
    b1, b2 = uk["bilance1"][:, r], uk["bilance2"][:, r]
    doy = np.array([d.timetuple().tm_yday for d in tydny])
    H = _harm(doy, 2)[:, 1:]
    inter = np.column_stack([v * d1 for v in (b1, b2, uk["bilance4"][:, r], uk["bilance13"][:, r], uk["zasoba"][:, r])])
    X = np.column_stack([U, dU, pred, np.sqrt(d1), lag(zm, 1), lag(zm, 2), np.maximum(b1, 0) ** 2,
                         np.minimum(b1, 0) ** 2, np.maximum(b2, 0) ** 2, inter, H, H * b1[:, None], H * d1[:, None]])
    return X, zm


def _hreben(X, y):
    m, s = X.mean(0), X.std(0) + 1e-9
    U, d, Vt = np.linalg.svd((X - m) / s, full_matrices=False)
    ym = y.mean()
    a = U.T @ (y - ym)
    nej = None
    for lam in len(y) * np.logspace(-4, 1, 16):
        f = d ** 2 / (d ** 2 + lam)
        gcv = ((y - ym - U @ (f * a)) ** 2).sum() / (len(y) - 1 - f.sum()) ** 2
        if nej is None or gcv < nej[0]:
            nej = (gcv, Vt.T @ (f / d * a))
    return lambda Z: ym + (Z - m) / s @ nej[1]


def zbytky(tydny, uk, mapa):
    """(skutečná změna, zbytek po předpovědi z jiných let) [týden, region]; NaN = nelze."""
    blok = np.array([(d.year - 2000) // 3 for d in tydny])
    Y, E = np.full((len(tydny), NR), np.nan), np.full((len(tydny), NR), np.nan)
    for r in range(NR):
        X, y = priznaky(tydny, uk, mapa, r)
        Y[:, r] = y
        ok = ~np.isnan(X).any(1) & ~np.isnan(y)
        for b in np.unique(blok):
            uc, te = ok & (blok != b), ok & (blok == b)
            if te.any():
                E[te, r] = y[te] - _hreben(X[uc], y[uc])(X[te])
    return Y, E


# ---------- služby a střídání ----------
def pololeti(d):
    """Pořadí pololetí; říjen–březen patří k sobě."""
    return d.year * 2 + (1 if d.month >= 10 else -1 if d.month <= 3 else 0)


class Rozpis:
    """Služby z řady kódů hlavního autora. Přerušení jménem −1 službu ukončí."""

    def __init__(self, tydny, autor, na, ctvrtleti=False):
        autor = np.asarray(autor)
        zac = [i for i in range(len(autor)) if autor[i] >= 0 and (i == 0 or autor[i] != autor[i - 1])]
        self.zac = np.array(zac)
        self.autor = autor[self.zac]
        self.na = na
        # neznámý týden uprostřed služby téhož člověka ji pro počítání nerozdělí
        self.nova = np.array([s == 0 or autor[zac[s]] != autor[zac[s - 1]] for s in range(len(zac))])
        self.delka = np.array([next((j for j in range(i, len(autor)) if autor[j] != autor[i]), len(autor)) - i
                               for i in zac])
        # střídání: předchozí týden má známého (jiného) autora
        self.stridani = np.array([s for s in range(1, len(zac)) if autor[zac[s] - 1] >= 0])
        vr = [tydny[i].year * 4 + (tydny[i].month - 1) // 3 if ctvrtleti else pololeti(tydny[i]) for i in zac]
        self.vrstva = np.unique(vr, return_inverse=True)[1]


@njit(cache=True)
def prehod(autor, vrstva, n, kroky, seminko):
    """n přehozených rozpisů: náhodné výměny nositelů uvnitř vrstvy, sousedé se nesmí shodovat."""
    np.random.seed(seminko)
    S = len(autor)
    a = autor.copy()
    out = np.empty((n, S), np.int64)
    # vrstvy jsou časově souvislé
    od, do = np.zeros(S, np.int64), np.zeros(S, np.int64)
    for i in range(S):
        j = i
        while j > 0 and vrstva[j - 1] == vrstva[i]:
            j -= 1
        k = i
        while k < S - 1 and vrstva[k + 1] == vrstva[i]:
            k += 1
        od[i], do[i] = j, k + 1
    for p in range(n + 1):
        for _ in range(kroky * S * (10 if p == 0 else 1)):
            i = np.random.randint(S)
            j = np.random.randint(od[i], do[i])
            if a[i] == a[j]:
                continue
            a[i], a[j] = a[j], a[i]
            spatne = False
            for k in (i, j):
                if (k > 0 and a[k] == a[k - 1]) or (k < S - 1 and a[k] == a[k + 1]):
                    spatne = True
            if spatne:
                a[i], a[j] = a[j], a[i]
        if p > 0:
            out[p - 1] = a
    return out


@njit(cache=True)
def soucty(autori, strid, E, na):
    """Součty skoků autorů: S[rozpis, autor, sloupec] a počty střídání N[rozpis, autor]."""
    P, H, R = len(autori), len(strid), E.shape[1]
    S, N = np.zeros((P, na, R)), np.zeros((P, na))
    for p in range(P):
        for h in range(H):
            b, a = autori[p, strid[h]], autori[p, strid[h] - 1]
            N[p, a] += 1
            N[p, b] += 1
            for r in range(R):
                S[p, b, r] += E[h, r]
                S[p, a, r] -= E[h, r]
    return S, N


def stat_T(S, N):
    return (S ** 2 / np.maximum(N, 1)[..., None]).sum((-1, -2))


def stat_P(S1, N1, S2, N2):
    return (S1 * S2 / np.sqrt(np.maximum(N1, 1) * np.maximum(N2, 1))[..., None]).sum((-1, -2))


def p_hodnota(t, nul):
    return (1 + (nul >= t - 1e-9).sum()) / (1 + len(nul))


def skoky(roz, E, posun=0):
    """Zbytky v týdnech střídání (posun −1 = týden předtím), jen úplné; vrací (indexy služeb, matice)."""
    st = roz.stridani
    e = E[roz.zac[st] + posun]
    ok = ~np.isnan(e).any(1)
    return st[ok], np.ascontiguousarray(e[ok])


def tydny_studie():
    d, out = dt.date(2000, 1, 4), []
    while d <= dt.date(2026, 11, 24):
        out.append(d)
        d += dt.timedelta(7)
    return out
