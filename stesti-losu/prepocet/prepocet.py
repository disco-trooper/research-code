"""Nezávislý přepočet hlavního výsledku podle slov PLAN.md (jen surové CSV).

uv run --no-project --with polars --with numpy --with numba python prepocet.py
"""

import json
import re
import sys
import zlib
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import polars as pl
from numba import njit

SUROVA = Path(__file__).resolve().parents[1] / "data/surova"
SEMINKO = 20261226
LOSU = 2000
COLS = [
    "tourney_id", "tourney_date", "match_num", "round", "score",
    "winner_id", "winner_seed", "winner_entry", "winner_age", "winner_rank",
    "loser_id", "loser_seed", "loser_entry", "loser_age", "loser_rank",
]
KOLA = ["Q1", "Q2", "Q3", "Q4", "Q5", "ER", "RR", "BR", "R128", "R64", "R32", "R16", "QF", "SF", "F"]
PAVOUK = ["R128", "R64", "R32", "R16", "QF", "SF", "F"]
KVALIFIKACE = {"Q1", "Q2", "Q3", "Q4", "Q5"}  # pozor, "QF" kvalifikace není
NAHRADNIK = {"LL", "ALT", "AL", "A"}
DEBUT_OD = {0: 19930101, 1: 19960101}  # 0 muži, 1 ženy


def nacti() -> pl.DataFrame:
    parts = []
    for path in sorted(SUROVA.glob("*_matches_*.csv")):
        if not re.fullmatch(r"(atp|wta)_matches_(futures_|qual_chall_|qual_itf_)?\d{4}\.csv", path.name):
            sys.exit(f"nečekaný soubor {path.name}")
        frame = pl.read_csv(path, columns=COLS, infer_schema=False).select(COLS)
        parts.append(frame.with_columns(sex=pl.lit(int(path.name.startswith("wta")), dtype=pl.Int8)))
    d = pl.concat(parts)
    d = d.with_columns(
        date=pl.col("tourney_date").cast(pl.Int32),
        w=pl.col("winner_id").cast(pl.Int64),
        l=pl.col("loser_id").cast(pl.Int64),
        rnd=pl.col("round").str.to_uppercase(),
        mn=pl.col("match_num").cast(pl.Int64, strict=False),
        score=pl.col("score").fill_null(""),
    ).filter(~pl.col("score").str.contains("(?i)bye"))
    d = d.unique(subset=["sex", "tourney_id", "rnd", "w", "l"], keep="first", maintain_order=True)
    unknown = set(d["rnd"].unique()) - set(KOLA)
    if unknown:
        sys.exit(f"neznámá kola {unknown}")
    return d.with_columns(
        ro=pl.col("rnd").replace_strict({k: i for i, k in enumerate(KOLA)}, return_dtype=pl.Int8),
        walkover=pl.col("score").str.contains("(?i)w/o|walkover"),
    ).sort(["date", "sex", "tourney_id", "ro", "mn"])


def pavouk(matches):
    """Matice listů (hráč nebo None za volný los) ze zápasů [(kolo, vítěz, poražený)], jinak None."""
    rounds = {m[0] for m in matches if m[0] != "BR"}
    if not rounds or not rounds <= set(PAVOUK):
        return None
    k = len(rounds)
    order = PAVOUK[-k:]
    if rounds != set(order):
        return None
    by = [dict() for _ in range(k)]
    n_matches = 0
    for rnd, w, l in matches:
        if rnd == "BR":
            continue
        i = order.index(rnd)
        if w == l or w in by[i] or l in by[i]:
            return None
        by[i][w] = by[i][l] = (w, l)
        n_matches += 1
    if len(by[-1]) != 2:
        return None
    used = 0
    leaves = []

    def walk(i, match):
        nonlocal used
        used += 1
        for p in match:
            if i == 0:
                leaves.append(p)
                continue
            prev = by[i - 1].get(p)
            if prev is None:
                if i != 1:
                    return False
                leaves.extend((p, None))
            elif prev[0] != p or not walk(i - 1, prev):
                return False
        return True

    final = next(iter(by[-1].values()))
    if not walk(k - 1, final) or used != n_matches:
        return None
    players = [p for p in leaves if p is not None]
    if len(players) != len(set(players)):
        return None
    return leaves


@njit(cache=False)
def ocekavane_vyhry(layouts, M, out):
    """layouts[k, slot] = index hráče nebo -1; out[hráč, k] = očekávaný počet výher."""
    n_draws, size = layouts.shape
    prob = np.empty(size)
    nxt = np.empty(size)
    for k in range(n_draws):
        for s in range(size):
            prob[s] = 1.0 if layouts[k, s] >= 0 else 0.0
        half = 1
        while half < size:
            for start in range(0, size, 2 * half):
                for side in range(2):
                    a0 = start + side * half
                    b0 = start + (1 - side) * half
                    for a in range(a0, a0 + half):
                        i = layouts[k, a]
                        if i < 0:
                            nxt[a] = 0.0
                            continue
                        beat = 0.0
                        there = 0.0
                        for b in range(b0, b0 + half):
                            j = layouts[k, b]
                            if j >= 0:
                                beat += prob[b] * M[i, j]
                                there += prob[b]
                        win = prob[a] * beat
                        out[i, k] += win
                        nxt[a] = win + prob[a] * (1.0 - there)
            prob[:] = nxt
            half *= 2


def sklon(e_c, L):
    """Sklon e na L (s konstantou) pro sloupce L; e_c je vycentrované."""
    L = np.asarray(L, dtype=np.float64)
    sx = L.sum(axis=0)
    sxx = np.einsum("i...,i...->...", L, L)
    return (e_c @ L) / (sxx - sx * sx / len(e_c))


def main(jmeno="cislo.json"):
    d = nacti()
    print("zápasů po odstranění duplicit:", d.height, file=sys.stderr)

    cols = ["sex", "tourney_id", "date", "rnd", "w", "l", "walkover",
            "winner_seed", "winner_entry", "winner_age", "winner_rank",
            "loser_seed", "loser_entry", "loser_age", "loser_rank"]
    rows = d.select(cols).rows()

    debut = {}
    main_dates = {}           # (sex, hráč) -> set dat hlavních soutěží (zápas)
    tours = {}                # (date, sex, tid) -> [zápasy hlavní soutěže]
    careers = {}              # (sex, hráč) -> set (date, tid)
    by_date = {}              # date -> [(vítěz, poražený)]
    for r in rows:
        sex, tid, day, rnd, w, l, wo = r[:7]
        kw, kl = (sex, w), (sex, l)
        for key in (kw, kl):
            debut.setdefault(key, day)  # řádky jsou seřazené podle data
        if not wo:
            by_date.setdefault(day, []).append((kw, kl))
        if rnd not in KVALIFIKACE:
            tours.setdefault((day, sex, tid), []).append(r)
            for key in (kw, kl):
                main_dates.setdefault(key, set()).add(day)
                careers.setdefault(key, set()).add((day, tid))

    first_ten = {}
    for key, ts in careers.items():
        if debut[key] >= DEBUT_OD[key[0]]:
            for order, t in enumerate(sorted(ts)[:10], 1):
                first_ten[(key, t)] = order

    elo, cnt = {}, {}
    tour_keys = sorted(tours)
    all_dates = sorted(set(by_date) | {k[0] for k in tour_keys})

    cov = {k: [] for k in ("elo", "n", "age", "rank", "order", "sex", "year", "exp_mean", "exp_actual",
                           "y", "y_before", "pid")}
    L_blocks = []
    stats = {"turnajů_s_hlavní_soutěží": len(tour_keys), "použitelných_losů": 0, "losů_s_řádkem": 0}
    ti = 0
    for day in all_dates:
        # turnaje začínající dnes: síla jen z dřívějších dat
        while ti < len(tour_keys) and tour_keys[ti][0] == day:
            _, sex, tid = tour_keys[ti]
            ti += 1
            if day > 20210430:
                continue
            ms = tours[(day, sex, tid)]
            players = {p for m in ms for p in (m[4], m[5])}
            if not 16 <= len(players) <= 128:
                continue
            leaves = pavouk([(m[3], m[4], m[5]) for m in ms])
            if leaves is None:
                continue
            info = {}
            for m in ms:
                for pid, seed, entry, age, rank in ((m[4], *m[7:11]), (m[5], *m[11:15])):
                    rec = info.setdefault(pid, [None, None, None, None])
                    for x, value in enumerate((seed, entry, age, rank)):
                        if rec[x] is None and value not in (None, ""):
                            rec[x] = value
            seeded = {p for p, rec in info.items() if rec[0] is not None}
            size = len(leaves)
            if len(seeded) != size // 4 or any(
                sum(p in seeded for p in leaves[s:s + 4]) != 1 for s in range(0, size, 4)
            ):
                continue
            stats["použitelných_losů"] += 1

            date_key = (day, tid)
            chosen = []
            for p in sorted(players):
                key = (sex, p)
                order = first_ten.get((key, date_key))
                entry = (info[p][1] or "").strip().upper()
                if order is not None and p not in seeded and entry not in NAHRADNIK:
                    chosen.append((p, order))
            if not chosen:
                continue
            stats["losů_s_řádkem"] += 1

            plist = sorted(players)
            idx = {p: i for i, p in enumerate(plist)}
            R = np.array([elo.get((sex, p), 1500.0) for p in plist])
            lg = np.log1p([cnt.get((sex, p), 0) for p in plist])
            dmat = (R[:, None] - R[None, :]) / 400.0
            z = (1.48983 * dmat + 0.18156 * (lg[:, None] - lg[None, :])
                 + 0.07913 * dmat * np.minimum(lg[:, None], lg[None, :]))
            M = 1.0 / (1.0 + np.exp(-z))

            actual = np.array([-1 if p is None else idx[p] for p in leaves], dtype=np.int32)
            free = np.array([s for s, p in enumerate(leaves) if p is not None and p not in seeded])
            rng = np.random.default_rng([SEMINKO, zlib.crc32(f"{sex}:{tid}".encode())])
            layouts = np.tile(actual, (LOSU + 1, 1))
            layouts[1:, free] = rng.permuted(np.tile(actual[free], (LOSU, 1)), axis=1)
            out = np.zeros((len(plist), LOSU + 1))
            ocekavane_vyhry(layouts, M, out)
            assert np.allclose(out.sum(axis=0), len(plist) - 1), (sex, tid)  # součet výher = počet zápasů
            assert np.allclose(M + M.T, 1.0), (sex, tid)

            sel = out[[idx[p] for p, _ in chosen]]
            mean = sel[:, 1:].mean(axis=1)
            L_blocks.append((sel - mean[:, None]).astype(np.float32))

            d0 = date(day // 10000, day // 100 % 100, day % 100)
            as_int = lambda x: x.year * 10000 + x.month * 100 + x.day
            lo, hi = as_int(d0 + timedelta(1462)), as_int(d0 + timedelta(1826))
            blo, bhi = as_int(d0 - timedelta(365)), as_int(d0 - timedelta(1))
            for (p, order), m_exp, row in zip(chosen, mean, sel):
                key = (sex, p)
                i = idx[p]
                cov["elo"].append(R[i])
                cov["n"].append(lg[i])
                cov["age"].append(float(info[p][2]) if info[p][2] is not None else np.nan)
                cov["rank"].append(float(info[p][3]) if info[p][3] is not None else np.nan)
                cov["order"].append(order)
                cov["sex"].append(sex)
                cov["year"].append(day // 10000)
                cov["exp_mean"].append(m_exp)
                cov["exp_actual"].append(row[0])
                cov["y"].append(any(lo <= x <= hi for x in main_dates[key]))
                cov["y_before"].append(any(blo <= x <= bhi for x in main_dates[key]))
                cov["pid"].append(p * 2 + sex)

        for kw, kl in by_date.get(day, ()):
            rw, rl = elo.get(kw, 1500.0), elo.get(kl, 1500.0)
            nw, nl = cnt.get(kw, 0), cnt.get(kl, 0)
            surprise = 1.0 - 1.0 / (1.0 + 10.0 ** ((rl - rw) / 400.0))
            elo[kw] = rw + 250.0 / (nw + 5) ** 0.4 * surprise
            elo[kl] = rl - 250.0 / (nl + 5) ** 0.4 * surprise
            cnt[kw], cnt[kl] = nw + 1, nl + 1

    L = np.concatenate(L_blocks)
    del L_blocks
    c = {k: np.asarray(v) for k, v in cov.items()}
    N = len(c["y"])
    stats.update(řádků=N, hráčů=len(np.unique(c["pid"])), mužů=int((c["sex"] == 0).sum()),
                 žen=int((c["sex"] == 1).sum()), podíl_hraje_v_5_roce=float(c["y"].mean()),
                 chybí_věk=int(np.isnan(c["age"]).sum()), chybí_pořadí=int(np.isnan(c["rank"]).sum()),
                 sd_štěstí=float(L[:, 0].std()), průměr_štěstí=float(L[:, 0].mean()),
                 nejvyšší_štěstí=float(L[:, 0].max()), nejnižší_štěstí=float(L[:, 0].min()),
                 průměr_abs_štěstí=float(np.abs(L[:, 0]).mean()),
                 startů_2015_2016=int(np.isin(c["year"], (2015, 2016)).sum()))

    age_missing = np.isnan(c["age"])
    rank_missing = np.isnan(c["rank"])
    age = np.where(age_missing, np.nanmean(c["age"]), c["age"])
    lrank = np.where(rank_missing, 0.0, np.log(np.where(rank_missing, 1.0, c["rank"])))
    z = lambda v: (v - v.mean()) / v.std()
    elo_z, age_z = z(c["elo"]), z(age)
    years = np.unique(c["year"])

    def design(exp_col):
        cols_ = [np.ones(N), elo_z, elo_z**2, c["n"], age_z, age_z**2, lrank,
                 age_missing, rank_missing, c["sex"], c["order"], exp_col]
        cols_ += [c["year"] == yr for yr in years[1:]]
        return np.column_stack(cols_).astype(np.float64)

    def residual(X, v):
        return v - X @ np.linalg.lstsq(X, v, rcond=None)[0]

    X = design(c["exp_mean"])

    def vysledek(y, level, X_=X, luck=None):
        luck = L if luck is None else luck
        e = residual(X_, y.astype(np.float64))
        e -= e.mean()
        slopes = sklon(e, luck[:, 0])
        null = np.concatenate([sklon(e, luck[:, 1 + i:1 + i + 200]) for i in range(0, LOSU, 200)])
        a = (1 - level) / 2
        q_lo, q_hi = np.quantile(null, [a, 1 - a])
        return {"číslo_b": 100 * float(slopes), "od_b": 100 * float(slopes - q_hi),
                "do_b": 100 * float(slopes - q_lo), "sd_nových_losů_b": 100 * float(null.std())}

    result = {"přehled": stats,
              "hlavní_95": vysledek(c["y"], 0.95),
              "kontrola_rok_před_99": vysledek(c["y_before"], 0.99)}

    # Jiná čtení nejednoznačných míst plánu (jen popis, hlavní číslo nemění).
    Lr = L - X.astype(np.float32) @ np.linalg.lstsq(X.astype(np.float32), L, rcond=None)[0]
    result["jiné_čtení_štěstí_očištěné_o_tytéž_proměnné"] = vysledek(c["y"], 0.95, luck=Lr)
    del Lr
    result["jiné_čtení_výhry_ze_skutečného_losu"] = vysledek(c["y"], 0.95, X_=design(c["exp_actual"]))

    text = json.dumps(result, ensure_ascii=False, indent=2)
    Path(__file__).with_name(jmeno).write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
