"""Výpočet míry S, intervalu, laťky Z a předem daných vět. Data nečte, výsledek nezná."""
from typing import NamedTuple
import numpy as np

HRANICE = {"spotrebitel": [1996, 2005, 2015, 2025], "vyrobce": [2000, 2012, 2025]}
SPOLECNE = {"CP01": "jídlo", "C10": "jídlo", "CP02": "pití a tabák", "C11": "pití a tabák", "C12": "pití a tabák",
            "CP03": "oděvy a obuv", "C13": "oděvy a obuv", "C14": "oděvy a obuv", "C15": "oděvy a obuv",
            "CP05": "vybavení bytu", "C27": "vybavení bytu", "C31": "vybavení bytu",
            "CP07": "vozidla", "C29": "vozidla", "C30": "vozidla",
            "CP09": "volný čas", "C18": "volný čas", "C32": "volný čas"}


class Sada(NamedTuple):
    L: np.ndarray        # logaritmus ceny: rok x země x položka, NaN = země položku nemá
    roky: list
    polozky: list
    hranice: list
    skupiny: np.ndarray  # jméno skupiny zboží pro každou položku


def sada(L, roky, polozky, hranice):
    oddil = [p[:4] if p.startswith("CP") else p[:3] for p in polozky]
    return Sada(L, list(roky), list(polozky), hranice, np.array([SPOLECNE.get(o, o) for o in oddil]))


def obdobi(hranice, tri=False):
    """[(roky začátku, roky konce, délka)]; tři = tříleté průměry s ročním odstupem"""
    if not tri:
        return [([a], [b], b - a) for a, b in zip(hranice, hranice[1:])]
    n = len(hranice) - 1
    zac = [[hranice[0] + j for j in range(3)]] + [[b + j for j in (1, 2, 3)] for b in hranice[1:-1]]
    kon = [[b - j for j in (3, 2, 1)] for b in hranice[1:-1]] + [[hranice[-1] - j for j in (2, 1, 0)]]
    return [(zac[i], kon[i], kon[i][1] - zac[i][1]) for i in range(n)]


def tempa(L, roky, ob):
    """období x země x položka: % za rok proti průměru země"""
    k = {r: i for i, r in enumerate(roky)}
    T = np.stack([(L[[k[r] for r in b]].mean(0) - L[[k[r] for r in a]].mean(0)) / d * 100 for a, b, d in ob])
    return T - np.nanmean(T, axis=2, keepdims=True)


def poradi(T):
    """místo tempa pořadí uvnitř země, od −0,5 do 0,5"""
    r = np.full_like(T, np.nan)
    for t in range(T.shape[0]):
        for g in range(T.shape[1]):
            m = np.where(~np.isnan(T[t, g]))[0]
            r[t, g, m] = np.argsort(np.argsort(T[t, g, m])) / (len(m) - 1) - .5
    return r


def slozky(P, F):
    """příspěvek každé položky k čitateli a jmenovateli; jen dvojice různých zemí"""
    m = ~np.isnan(P[0])
    k = m.sum(0)
    P, F = np.where(m, P, 0.), np.where(m, F, 0.)
    par = lambda a, b: ((a.sum(1) * b.sum(1) - (a * b).sum(1)) / (k * (k - 1))).sum(0)
    return par(P, F), par(P, P)


def spoj(cv, skupiny, vahy):
    """vážené S několika sad, chyba vynecháváním společných skupin, S každé sady"""
    jm = sorted(set().union(*skupiny))
    S = np.array([c.sum() / v.sum() for c, v in cv])
    J = np.empty((len(cv), len(jm)))
    for i, ((c, v), s) in enumerate(zip(cv, skupiny)):
        ix = np.searchsorted(jm, s)
        J[i] = (c.sum() - np.bincount(ix, c, len(jm))) / (v.sum() - np.bincount(ix, v, len(jm)))
    w = np.asarray(vahy, float) / np.sum(vahy)
    chyba = lambda j: float(np.sqrt((len(jm) - 1) / len(jm) * ((j - j.mean()) ** 2).sum()))
    return {"S": float(w @ S), "chyba": chyba(w @ J), "S_sad": S.tolist(), "chyba_sad": [chyba(j) for j in J],
            "bez_skupiny": dict(zip(map(str, jm), (w @ J).round(4).tolist()))}


def odhad(sady, vahy, tri=False, konec=None, rank=False, vynech=None):
    """hlavní míra i její kontroly; konec = jiný poslední rok, vynech = pro každou sadu seznam položek"""
    cv, sk = [], []
    for i, s in enumerate(sady):
        h = s.hranice[:-1] + [konec] if konec else s.hranice
        T = tempa(s.L, s.roky, obdobi(h, tri))
        if rank:
            T = poradi(T)
        ok = np.ones(len(s.polozky), bool) if vynech is None else ~np.isin(s.polozky, vynech[i])
        c, v = slozky(T[:-1], T[1:])
        cv.append((c[ok], v[ok])); sk.append(s.skupiny[ok])
    return spoj(cv, sk, vahy)


# --- laťka stálého tempa -------------------------------------------------------------------------

def rocni_vykyvy(s, prvni, posledni, zpozdeni=3):
    """společné kolísání ročních změn uvnitř jednoho období: kovariance různých zemí pro zpoždění 0..3"""
    k = {r: i for i, r in enumerate(s.roky)}
    d = np.diff(s.L[k[prvni]:k[posledni] + 1], axis=0) * 100
    d = d - np.nanmean(d, axis=2, keepdims=True)
    d = d - d.mean(0)
    m = ~np.isnan(d[0]); z = m.sum(0); d = np.where(m, d, 0.); n = len(d)
    g = []
    for h in range(zpozdeni + 1):
        a, b = d[:n - h], d[h:]
        g.append((((a.sum(1) * b.sum(1) - (a * b).sum(1)) / (z * (z - 1))).sum(0) / n).mean())
    return np.array(g), n


def ar1(g, n):
    """rozptyl a závislost let AR(1), které po odečtení průměru období dají změřené kovariance g"""
    i = np.arange(n); M = np.eye(n) - 1 / n
    nej = (np.inf, 0., 0.)
    for r in np.arange(-.9, .951, .01):
        E = M @ r ** np.abs(i[:, None] - i[None]) @ M if r else M
        e = np.array([np.trace(E, h) / n for h in range(len(g))])
        v = max(e @ g / (e @ e), 0.)
        c = ((g - v * e) ** 2).sum()
        if c < nej[0]:
            nej = (c, v, r)
    return nej[1], nej[2]


def latka(s):
    """S, které by vyšlo při dokonale stálém tempu a změřených společných ročních výkyvech"""
    P = tempa(s.L, s.roky, obdobi(s.hranice))[:-1]
    vc, rust, popis = 0., 0., []
    delky = np.diff(s.hranice)
    for p in range(len(P)):
        g, n = rocni_vykyvy(s, s.hranice[p], s.hranice[p + 1])
        v, r = ar1(g, n)
        spolecne = slozky(P[p:p + 1], P[p:p + 1])[1].mean()
        i, j = np.arange(n), np.arange(n, n + delky[p + 1])
        kor = lambda a, b: (r ** np.abs(a[:, None] - b[None])).mean() if r else float((a[:, None] == b[None]).mean())
        vc += spolecne; rust += v * (kor(i, i) - kor(i, j))
        popis.append({"obdobi": [s.hranice[p], s.hranice[p + 1]], "rocni_vykyv": float(np.sqrt(v)), "zavislost_let": float(r)})
    # záporné číslo znamená, že výkyvy vysvětlí celý rozptyl temp: stálé tempo pak nejde od střídání odlišit
    return {"Z": float(max(1 - rust / vc, 0)), "Z_bez_meze": float(1 - rust / vc), "obdobi": popis}


# --- předem dané věty ----------------------------------------------------------------------------

def zaver(o, k, Z, tri, konec2019):
    """o, tri, konec2019 = výstupy odhad(); k = násobek chyby; Z = laťka stálého tempa"""
    S, lo, hi = o["S"], o["S"] - k * o["chyba"], o["S"] + k * o["chyba"]
    duvody = []
    if abs(o["S_sad"][0] - o["S_sad"][1]) > .5: duvody.append("sady se liší o víc než 0,5")
    if abs(tri["S"] - S) > .25: duvody.append("tříleté hranice posunou S o víc než 0,25")
    if abs(konec2019["S"] - S) > .25: duvody.append("konec 2019 posune S o víc než 0,25")
    nula, stale = lo > 0, hi < Z
    if duvody:
        kod, veta = "bez závěru", "Bez hlavního závěru: výsledek závisí na volbě dat nebo let."
    elif lo > .5:
        kod, veta = "většina vydržela", "Většina náskoku vydržela; prodlužovat společné minulé tempo se vyplácelo víc než čekat zastavení."
    elif hi < .5:
        kod, veta = "většina zmizela", "Většina náskoku zmizela; prodlužovat společné minulé tempo škodilo."
    elif nula and stale:
        kod, veta = "oba tábory", f"Mýlí se oba tábory: minulé tempo je třeba srazit asi o {round(100 * (1 - S))} % (rozmezí {round(100 * (1 - hi))} až {round(100 * (1 - lo))} %)."
    elif nula:
        kod, veta = "padlo střídání", "Padlo jen úplné střídání vítězů; kolik náskoku vydrží, přesně nevíme."
    elif stale:
        kod, veta = "padlo stálé tempo", "Padlo jen stálé tempo; zda z náskoku něco zbude, nevíme."
    else:
        kod, veta = "nevíme", "Nevíme."
    dovetky = []
    if kod == "většina vydržela":
        dovetky.append("Náskok se zrychlil." if lo > 1 else "Přesto ho ubylo víc, než čeká stálé tempo." if stale else "Stálé tempo tím vyvráceno není.")
    if kod == "většina zmizela":
        dovetky.append("Padlo i stálé tempo." if stale else "Od stálého tempa s ročními výkyvy to ale neumíme odlišit.")
        dovetky.append("Pořadí se obrátilo." if hi < 0 else "Část náskoku ale průkazně zbyla." if nula else "Nejde vyloučit, že zmizel celý.")
    if not duvody:
        dovetky.append(f"I dokonale stálé tempo by tu kvůli společným ročním výkyvům dalo jen asi {Z:.2f}, ne 1.".replace(".", ",", 1))
    elif duvody[0].startswith("sady") and o["S_sad"][0] > o["S_sad"][1]:
        dovetky.append("Není to důkaz proti žádnému táboru: takový rozdíl sad může vyrobit i dokonale stálé tempo, protože ceny výrobců kolísají v cyklech.")
    return {"kod": kod, "veta": veta, "dovetky": dovetky, "duvody": duvody, "S": S, "interval": [lo, hi], "Z": Z,
            "padlo_stridani": bool(nula), "padlo_stale_tempo": bool(stale)}
