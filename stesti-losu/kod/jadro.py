"""Štěstí při losu, odhad a pravidla závěru. Nic tu nečte soubory s kariérou."""
import hashlib
from pathlib import Path

import numba as nb
import numpy as np
import polars as pl

B = (1.48983471, 0.18156394, 0.07912583)
NOVYCH = 2000
SEMINKO = 20261226
MEZ = 0.025


def sance(elo: np.ndarray, n: np.ndarray) -> np.ndarray:
    """P[i, j] = šance, že i porazí j."""
    d, l = (elo[:, None] - elo) / 400, np.log1p(n)
    return 1 / (1 + np.exp(-(B[0] * d + B[1] * (l[:, None] - l) + B[2] * d * np.minimum(l[:, None], l))))


@nb.njit(cache=True)
def projdi(P, X):
    """Pro každý los X[r] (hráč na místě) očekávané výhry v 1. kole a celkem, podle hráčů."""
    R, n = X.shape
    prvni, celkem = np.empty((R, n)), np.empty((R, n))
    for r in range(R):
        x = X[r]
        dosel, soucet = np.ones(n), np.zeros(n)
        w = 1
        while w < n:
            dal = np.empty(n)
            for i in range(n):
                s = 0.0
                b = ((i // w) ^ 1) * w
                for j in range(b, b + w):
                    s += P[x[i], x[j]] * dosel[j]
                dal[i] = dosel[i] * s
            dosel = dal
            soucet += dosel
            if w == 1:
                for i in range(n):
                    prvni[r, x[i]] = dosel[i]
            w *= 2
        for i in range(n):
            celkem[r, x[i]] = soucet[i]
    return prvni, celkem


def prumer_1_kola(P: np.ndarray, nas: np.ndarray) -> np.ndarray:
    """Přesný průměr 1. kola přes všechny losy, které nechají nasazené na místě (jen pro nenasazené)."""
    s, u = np.flatnonzero(nas), np.flatnonzero(~nas)
    v = np.full(len(nas), np.nan)
    ostatni = (P[np.ix_(u, u)].sum(1) - 0.5) / (len(u) - 1)
    v[u] = (P[np.ix_(u, s)].sum(1) + (len(u) - len(s)) * ostatni) / len(u)
    return v


def losy_turnaje(elo, n, nas, klic: str, novych: int = NOVYCH):
    """Štěstí v 1. kole a z celého pavouka: řádek 0 skutečný los, další nové losy; navíc průměr celého pavouka."""
    P, k = sance(elo, n), len(elo)
    rng = np.random.default_rng(int.from_bytes(hashlib.sha256(f"{SEMINKO}|{klic}".encode()).digest()[:8], "big"))
    u = np.flatnonzero(~nas)
    X = np.tile(np.arange(k), (novych + 1, 1))
    X[1:, u] = rng.permuted(np.tile(u, (novych, 1)), axis=1)
    prvni, celkem = projdi(P, X)
    stred = celkem[1:].mean(0)
    return prvni - prumer_1_kola(P, nas), celkem - stred, stred


def spocti_losy(pole: pl.DataFrame, slozka: Path, blok: int = 1000, novych: int = NOVYCH) -> None:
    """Uloží štěstí výběru po blocích turnajů; hotové bloky přeskočí. Nakonec složí skutecne.npz, nove_celek.npy a nove_prvni.npy."""
    slozka.mkdir(parents=True, exist_ok=True)
    if (slozka / "hotovo").exists():
        return
    skupiny = [g for _, g in pole.filter(pl.col("v").any().over("sex", "tourney_id")).group_by(["sex", "tourney_id"], maintain_order=True)]
    cesty = []
    for b in range(0, len(skupiny), blok):
        f = slozka / f"blok_{b // blok:03d}.npz"
        cesty.append(f)
        if f.exists():
            continue
        F, A, S = [], [], []
        for g in skupiny[b: b + blok]:
            v = g["v"].to_numpy()
            prvni, celkem, stred = losy_turnaje(g["elo"].to_numpy(), g["n"].to_numpy(), g["seed"].is_not_null().to_numpy(), f"{g['sex'][0]}|{g['tourney_id'][0]}", novych)
            F.append(prvni[:, v].astype("f4")); A.append(celkem[:, v].astype("f4")); S.append(stred[v])
        docasny = f.with_suffix(".tmp.npz")
        np.savez(docasny, prvni=np.concatenate(F, 1), celek=np.concatenate(A, 1), stred=np.concatenate(S))
        docasny.rename(f)
    skut = {"stred": np.concatenate([np.load(f)["stred"] for f in cesty])}
    for jm in ("prvni", "celek"):
        w = np.concatenate([np.load(f)[jm] for f in cesty], 1)
        skut[jm] = w[0].astype(float)
        np.save(slozka / f"nove_{jm}.npy", w[1:])
        del w
    np.savez(slozka / "skutecne.npz", **skut)
    (slozka / "hotovo").write_text(str(len(skut["stred"])))
    for f in cesty:
        f.unlink()


def baze(v: pl.DataFrame, stred: np.ndarray) -> np.ndarray:
    """Ortonormální báze údajů známých před losem (řádky = výběr)."""
    G = lambda c: v[c].to_numpy().astype(float)
    e, vek, por = G("elo") / 400, np.nan_to_num(G("age")) / 10, G("rank")
    rok = v["day"].cast(pl.Int32).cast(pl.Date).dt.year().to_numpy()
    s = [e, e * e, np.log1p(G("n")), vek, vek**2, np.isnan(G("age")), np.isnan(por), np.log(np.nan_to_num(por, nan=1)),
         v["sex"].to_numpy() == "W", G("k"), stred] + [rok == r for r in np.unique(rok)[1:]]
    X = np.column_stack([np.asarray(z, float) for z in s])
    X = X - X.mean(0)
    sd = X.std(0)
    X = np.c_[np.ones(len(X)), X[:, sd > 0] / sd[sd > 0]]
    U, h, _ = np.linalg.svd(X, full_matrices=False)
    return U[:, h > 1e-8 * h[0]]


def zbytek(y: np.ndarray, U: np.ndarray) -> np.ndarray:
    return y - U @ (U.T @ y)


def sklon(L: np.ndarray, r: np.ndarray) -> float:
    return float((L @ r) / (L @ L))


def sklony(W: np.ndarray, R: np.ndarray, vyb: np.ndarray | None = None, kus: int = 200) -> np.ndarray:
    """Sklon pro každý nový los (řádky W) a každý sloupec zbytků R."""
    v = []
    for a in range(0, len(W), kus):
        w = np.asarray(W[a: a + kus] if vyb is None else W[a: a + kus][:, vyb], float)
        v.append((w @ R) / (w * w).sum(1).reshape(-1, *[1] * (R.ndim - 1)))
    return np.concatenate(v)


def chyba_po_hracich(L: np.ndarray, r: np.ndarray, pid: np.ndarray) -> float:
    z = L * (r - sklon(L, r) * L)
    return float(np.sqrt((np.bincount(np.unique(pid, return_inverse=True)[1], z) ** 2).sum()) / (L @ L))


def odhad(y, v: pl.DataFrame, stred, L, W, vyb=None) -> dict:
    """Číslo, 95% a 99% interval z nových losů. `vyb` = část výběru."""
    vyb = np.ones(len(L), bool) if vyb is None else vyb
    y, L = np.asarray(y, float)[vyb], L[vyb]
    r = zbytek(y, baze(v.filter(pl.Series(vyb)), stred[vyb]))
    b, nahoda = sklon(L, r), sklony(W, r, None if vyb.all() else vyb)
    q = np.quantile(nahoda, [0.005, 0.025, 0.975, 0.995])
    pid = v["pid"].to_numpy()[vyb]
    return {"číslo": b, "od": b - q[2], "do": b - q[1], "od99": b - q[3], "do99": b - q[0], "chyba": float(nahoda.std()),
            "chyba po hráčích": chyba_po_hracich(L, r, pid), "řádků": len(y), "hráčů": len(np.unique(pid)), "průměr": float(y.mean())}


def zaver(h: dict, kontrola: dict | None = None, mez: float = MEZ) -> str:
    """Předem daný závěr podle dodatku 2 v PLAN.md."""
    if kontrola is not None and not kontrola["od99"] <= 0 <= kontrola["do99"]:
        return "neplatí"
    if h["od"] > 0:
        return "šťastný los pomáhá"
    if h["do"] < 0:
        return "šťastný los škodí"
    return "velký účinek vylučujeme" if -mez < h["od"] and h["do"] < mez else "nevíme"


def veta(h: dict, kontrola: dict, bezna: float, mez: float = MEZ) -> str:
    """Hotové znění závěru i s velikostí, kterou studie poznat neumí."""
    cz = lambda x: f"{100 * x:+.2f}".replace(".", ",").replace("-", "−")
    z, rozsah = zaver(h, kontrola, mez), f"{cz(h['od'])} až {cz(h['do'])} bodu"
    if z == "neplatí":
        return "Výsledek neplatí, selhala kontrola na roce před turnajem."
    if z == "nevíme":
        t = f"Nevíme: výsledek se snese s nulou i s účinkem nad 2,5 bodu ({rozsah} na jednu výhru navíc)."
    elif z == "velký účinek vylučujeme":
        t = (f"Velký trvalý účinek vylučujeme: jedna výhra navíc mění šanci hrát v pátém roce hlavní soutěž o {rozsah}. Nulu jsme nedokázali: "
             "účinek 1 bodu by studie nepoznala asi ve dvou třetinách případů, 1,5 bodu ve 40 % a 2 body v 16 %.")
    else:
        t = (f"Šťastný los na začátku {'zvyšuje' if h['od'] > 0 else 'snižuje'} šanci hrát v pátém roce hlavní soutěž: {cz(h['číslo'])} bodu na jednu výhru navíc, "
             f"interval {rozsah}, tedy {100 * h['od'] / bezna:.0f} až {100 * h['do'] / bezna:.0f} % běžné souvislosti.".replace("-", "−"))
        if min(abs(h["od"]), abs(h["do"])) < mez:
            t += " Účinek může být i malý."
    return t + " Číslo je přepočet na celou výhru; obvyklý los dal asi sedminu výhry."
