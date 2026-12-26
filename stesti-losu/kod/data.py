"""Načtení archivu a výběr. Sloupce se jmény se nečtou. Štěstí ani výsledky se tu nepočítají."""
from pathlib import Path

import numba as nb
import numpy as np
import polars as pl

KOREN = Path(__file__).resolve().parents[1]
SUROVA = KOREN / "data/surova"
STRANA = ["id", "seed", "entry", "age", "rank"]
SLOUPCE = ["tourney_id", "tourney_date", "match_num", "score", "round"] + [f"{s}_{c}" for s in ("winner", "loser") for c in STRANA]
KOLA = {"ER": 0, "Q1": 1, "Q2": 2, "Q3": 3, "Q4": 4, "Q5": 5, "R128": 6, "R64": 7, "R32": 8, "RR": 8.5,
        "R16": 9, "QF": 10, "SF": 11, "BR": 12, "F": 13, "f": 13}
KOLA = {k: float(v) for k, v in KOLA.items()}
ZAPAS = ["sex", "tourney_id", "round", "winner_id", "loser_id"]  # kvalifikace žen jsou zčásti ve dvou souborech, zápas se bere jednou
KVALIFIKACE = ["ER", "Q1", "Q2", "Q3", "Q4", "Q5"]
NAHRADNICI = ["LL", "ALT", "AL", "A"]
OD = {"M": "1993-01-01", "W": "1996-01-01"}
DO = "2021-04-30"
ZENY = 10**8  # posun čísla hráčky, aby se čísla mužů a žen nepotkala


def den(iso: str) -> int:
    return int(np.datetime64(iso, "D").astype(int))


def nacti_zapasy(slozka: Path = SUROVA) -> pl.DataFrame:
    kusy = []
    for f in sorted(slozka.glob("*_matches*.csv")):
        pohlavi = "M" if f.name.startswith("atp") else "W"
        kusy.append(pl.read_csv(f, columns=SLOUPCE, infer_schema=False).select(SLOUPCE).with_columns(sex=pl.lit(pohlavi)))
    cela = ["tourney_date", "match_num", "winner_id", "loser_id", "winner_seed", "loser_seed", "winner_rank", "loser_rank"]
    d = pl.concat(kusy).with_columns(
        [pl.col(c).cast(pl.Float64, strict=False).cast(pl.Int64, strict=False) for c in cela]
        + [pl.col(c).cast(pl.Float64, strict=False) for c in ("winner_age", "loser_age")]
        + [pl.col(c).fill_null("").str.to_uppercase() for c in ("winner_entry", "loser_entry")]
    )
    posun = pl.when(pl.col("sex") == "W").then(ZENY).otherwise(0)
    return d.with_columns(
        day=pl.col("tourney_date").cast(pl.Utf8).str.to_date("%Y%m%d", strict=False).cast(pl.Int32).cast(pl.Int64),
        ro=pl.col("round").replace_strict(KOLA, default=8, return_dtype=pl.Float64),
        hlavni=~pl.col("round").is_in(KVALIFIKACE),
        kontumace=pl.col("score").fill_null("").str.contains("W/O"),
        winner_id=pl.col("winner_id") + posun, loser_id=pl.col("loser_id") + posun,
    ).drop_nulls(["day", "winner_id", "loser_id", "tourney_id"]).sort("day", "tourney_id", "ro", "match_num", maintain_order=True).unique(ZAPAS, keep="first", maintain_order=True)


@nb.njit(cache=True)
def _elo(w, l, day, wo, hracu):
    E = np.full(hracu, 1500.0); N = np.zeros(hracu)
    E0 = E.copy(); N0 = N.copy(); D = np.full(hracu, -10**9)
    v = np.empty((len(w), 6))
    for i in range(len(w)):
        for p in (w[i], l[i]):
            if D[p] != day[i]:
                D[p] = day[i]; E0[p] = E[p]; N0[p] = N[p]
        a, b = w[i], l[i]
        v[i, 0], v[i, 1], v[i, 2], v[i, 3] = E0[a], N0[a], E0[b], N0[b]
        if not wo[i]:
            p = 1 / (1 + 10 ** ((E[b] - E[a]) / 400))
            ka, kb = 250 / (N[a] + 5) ** 0.4, 250 / (N[b] + 5) ** 0.4
            E[a] += ka * (1 - p); E[b] -= kb * (1 - p); N[a] += 1; N[b] += 1
        v[i, 4], v[i, 5] = E[a], E[b]
    return v


def pridej_elo(d: pl.DataFrame) -> pl.DataFrame:
    """Elo a počet zápasů z turnajů s dřívějším začátkem (w_elo, w_n, …) a Elo po zápase (…_elo_po)."""
    w, l = d["winner_id"].to_numpy(), d["loser_id"].to_numpy()
    _, ix = np.unique(np.r_[w, l], return_inverse=True)
    v = _elo(ix[: len(w)], ix[len(w):], d["day"].to_numpy(), d["kontumace"].to_numpy(), ix.max() + 1)
    jm = ["winner_elo", "winner_n", "loser_elo", "loser_n", "winner_elo_po", "loser_elo_po"]
    return d.with_columns([pl.Series(j, v[:, k]) for k, j in enumerate(jm)])


def ucasti(d: pl.DataFrame) -> pl.DataFrame:
    """Hráč × turnaj s hlavní soutěží: den, pořadí hlavní soutěže, první den v datech, Elo po turnaji."""
    al = pl.concat([d.select("sex", "tourney_id", "day", "ro", "hlavni", pid=f"{s}_id", elo_po=f"{s}_elo_po") for s in ("winner", "loser")])
    prvni = al.group_by("pid").agg(prvni=pl.col("day").min())
    u = al.filter("hlavni").sort("day", "ro", maintain_order=True).group_by("sex", "pid", "tourney_id").agg(pl.col("day").min(), pl.col("elo_po").last())
    return u.sort("pid", "day", "tourney_id").with_columns(k=pl.int_range(1, pl.len() + 1).over("pid")).join(prvni, on="pid").sort("pid", "day", "tourney_id")


def slozit(zapasy: list[tuple[int, int, float]]) -> list[int] | None:
    """Pavouk z dvojic (vítěz, poražený, kolo): hráči v pořadí míst, nebo None, když si výsledky odporují."""
    kola = sorted({r for *_, r in zapasy})
    n = len(zapasy) + 1
    if n not in (16, 32, 64, 128) or kola != [float(r) for r in (6, 7, 8, 9, 10, 11, 13)][-int(np.log2(n)):]:
        return None
    uzly: dict[int, list[int]] = {}
    for j, r in enumerate(kola):
        nove: dict[int, list[int]] = {}
        z = [(w, l) for w, l, q in zapasy if q == r]
        if len(z) != n >> (j + 1):
            return None
        for w, l in z:
            a, b = (uzly.pop(w, None), uzly.pop(l, None)) if j else ([w], [l])
            if a is None or b is None or w in nove:
                return None
            nove[w] = a + b
        uzly = nove
    (strom,) = uzly.values()
    return strom if len(set(strom)) == n else None


def pavouky(d: pl.DataFrame) -> tuple[pl.DataFrame, dict]:
    """Místa v použitelných pavoucích (řádek = hráč na místě) a počty vyřazených turnajů."""
    m = d.filter(pl.col("hlavni") & ~pl.col("round").is_in(["RR", "BR", "f"]))
    duvody = {"turnajů s vyřazovací hlavní soutěží": 0, "pavouk nejde složit": 0, "nasazených není čtvrtina": 0, "čtveřice bez právě jednoho nasazeného": 0, "použitelných": 0}
    casti = []
    for (sex, tid), g in m.group_by(["sex", "tourney_id"], maintain_order=True):
        duvody["turnajů s vyřazovací hlavní soutěží"] += 1
        strom = slozit(list(zip(g["winner_id"].to_list(), g["loser_id"].to_list(), g["ro"].to_list())))
        if strom is None:
            duvody["pavouk nejde složit"] += 1
            continue
        g1 = g.filter(pl.col("ro") == g["ro"].min())
        h = pl.concat([g1.select(pid=f"{s}_id", **{c: f"{s}_{c}" for c in ("seed", "entry", "age", "rank", "elo", "n")}) for s in ("winner", "loser")])
        h = pl.DataFrame({"pid": strom, "misto": range(len(strom))}).join(h, on="pid", how="left", maintain_order="left")
        nas = h["seed"].is_not_null().to_numpy()
        if nas.sum() * 4 != len(strom):
            duvody["nasazených není čtvrtina"] += 1
            continue
        if (nas.reshape(-1, 4).sum(1) != 1).any():
            duvody["čtveřice bez právě jednoho nasazeného"] += 1
            continue
        duvody["použitelných"] += 1
        vyhry = g.group_by(pid="winner_id").agg(vyhry=pl.len())
        casti.append(h.join(vyhry, on="pid", how="left", maintain_order="left").with_columns(
            pl.col("vyhry").fill_null(0), sex=pl.lit(sex), tourney_id=pl.lit(tid), day=pl.lit(g["day"].min(), dtype=pl.Int64)))
    return pl.concat(casti), duvody


def vyber(pole: pl.DataFrame, u: pl.DataFrame) -> tuple[pl.DataFrame, dict]:
    """Označí v pavoucích řádky zkoumaného výběru (sloupec `v`)."""
    p = pole.join(u.select("pid", "tourney_id", "k", "prvni"), on=["pid", "tourney_id"], how="left", maintain_order="left")
    od = pl.when(pl.col("sex") == "M").then(den(OD["M"])).otherwise(den(OD["W"]))
    zac = (pl.col("k") <= 10) & (pl.col("prvni") >= od) & (pl.col("day") <= den(DO)) & pl.col("seed").is_null()
    nahr = pl.col("entry").is_in(NAHRADNICI)
    p = p.with_columns(nahradnik=nahr, v=zac & ~nahr).with_columns(s_nahradnikem=pl.col("nahradnik").any().over("sex", "tourney_id"))
    return p, {"nenasazených začátečníků": int(p.select(zac.sum()).item()), "z toho náhradníků": int(p.select((zac & nahr).sum()).item()), "řádků výběru": int(p["v"].sum())}


def zebricky(slozka: Path = SUROVA) -> pl.DataFrame:
    kusy = []
    for f in sorted(slozka.glob("*_rankings_*.csv")):
        r = pl.read_csv(f, columns=["ranking_date", "rank", "player"], infer_schema=False)
        kusy.append(r.select(
            pid=pl.col("player").cast(pl.Int64, strict=False) + (ZENY if f.name.startswith("wta") else 0),
            day=pl.col("ranking_date").str.to_date("%Y%m%d", strict=False).cast(pl.Int32).cast(pl.Int64),
            rank=pl.col("rank").cast(pl.Float64, strict=False).cast(pl.Int64, strict=False)))
    return pl.concat(kusy).drop_nulls()
