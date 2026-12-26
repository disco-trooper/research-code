"""Nezávislý přepočet hlavního výsledku podle zlevnovani/PLAN.md.

Spuštění:
  nice -n 15 uv run --with pandas --with numpy python zlevnovani/kod/prepocet.py <složka s daty>
"""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

# Zamčená čísla z dodatku plánu
W1, W2, MULT, Z = 0.753, 0.247, 2.51, 0.674
HICP_FILE, PPI_FILE = "prc_hicp_aind.tsv.gz", "sts_inppd_a.tsv.gz"
AGGREGATES = {"EA", "EA19", "EA20", "EA21", "EU", "EU27_2020", "EU28", "EEA"}
PPI_GEOS = ["DE", "FR", "IT", "SE"]
MERGED = [
    ["CP01", "C10"],
    ["CP02", "C11", "C12"],
    ["CP03", "C13", "C14", "C15"],
    ["CP05", "C27", "C31"],
    ["CP07", "C29", "C30"],
    ["CP09", "C18", "C32"],
]
GROUP_OF = {div: "+".join(g) for g in MERGED for div in g}
# Služby mezi čtyřmístnými položkami ECOICOP (rozdělení eurostatího agregátu SERV)
SERVICES = {
    "CP0314", "CP0322", "CP0411", "CP0412", "CP0432", "CP0442", "CP0443", "CP0444",
    "CP0513", "CP0533", "CP0562", "CP0723", "CP0724", "CP0731", "CP0732", "CP0733",
    "CP0734", "CP0735", "CP0736", "CP0810", "CP0914", "CP0915", "CP0923", "CP0935",
    "CP0941", "CP0942", "CP0960", "CP1010", "CP1020", "CP1030", "CP1040", "CP1050",
    "CP1111", "CP1112", "CP1120", "CP1211", "CP1240", "CP1252", "CP1253", "CP1254",
    "CP1255", "CP1262", "CP1270",
}


def load(path, codes_col, unit, pattern):
    raw = pd.read_csv(path, sep="\t", dtype=str)
    keys = raw.iloc[:, 0].str.split(",", expand=True)
    keys.columns = raw.columns[0].split("\\")[0].split(",")
    mask = (keys["unit"] == unit) & keys[codes_col].str.fullmatch(pattern)
    vals = raw.loc[mask].iloc[:, 1:]
    vals = vals.apply(lambda s: pd.to_numeric(s.str.strip().str.split().str[0], errors="coerce"))
    vals.columns = [int(c) for c in vals.columns]
    vals.index = pd.MultiIndex.from_arrays(
        [keys.loc[mask, codes_col], keys.loc[mask, "geo"]], names=["item", "geo"]
    )
    return vals


def complete(vals, last=2025, first=1996):
    """Řady bez mezery v letech first..last."""
    block = vals[list(range(first, last + 1))]
    return block[block.notna().all(axis=1) & (block > 0).all(axis=1)]


def select_hicp(vals, electronics=False):
    item = vals.index.get_level_values("item")
    geo = vals.index.get_level_values("geo")
    drop = item.str.startswith("CP06") | item.str.startswith("CP045") | (item == "CP0722")
    if not electronics:
        drop |= item.str.startswith("CP08") | item.str.startswith("CP091")
    return vals[~drop & ~geo.isin(AGGREGATES | {"TR"})]


def select_ppi(vals, electronics=False):
    item = vals.index.get_level_values("item")
    geo = vals.index.get_level_values("geo")
    prefixes = ["C19", "C20", "C24", "C21", "C3250"] + ([] if electronics else ["C26"])
    drop = np.zeros(len(vals), dtype=bool)
    for p in prefixes:
        drop |= item.str.startswith(p)
    return vals[~drop & geo.isin(PPI_GEOS)]


def two_countries(vals):
    n = vals.groupby(level="item").size()
    return vals[vals.index.get_level_values("item").isin(n[n >= 2].index)]


def windows(bounds, three_year):
    """Pro každé období (okno začátku, okno konce, délka v letech)."""
    out = []
    for k in range(len(bounds) - 1):
        a, b = bounds[k], bounds[k + 1]
        if not three_year:
            out.append(([a], [b], b - a))
            continue
        lo = list(range(a, a + 3)) if k == 0 else list(range(a + 1, a + 4))
        hi = list(range(b - 2, b + 1)) if k == len(bounds) - 2 else list(range(b - 3, b))
        out.append((lo, hi, float(np.mean(hi) - np.mean(lo))))
    return out


def transitions(vals, bounds, three_year=False):
    """Seznam přechodů (minulé, příští) jako tabulky položka x země, bez odečteného průměru."""
    logs = np.log(vals)
    wins = windows(bounds, three_year)
    tempo = [
        ((logs[hi].mean(axis=1) - logs[lo].mean(axis=1)) / length).unstack("geo")
        for lo, hi, length in wins
    ]
    return [(tempo[k], tempo[k + 1]) for k in range(len(tempo) - 1)]


def demean(t):
    return t - t.mean(axis=0)


def rankify(t):
    return (t.rank(axis=0) - 0.5) / t.count(axis=0) - 0.5


def contributions(past, future):
    """Na položku: průměr přes uspořádané dvojice A != B součinů x_A*y_B a x_A*x_B."""
    x = np.nan_to_num(past.to_numpy())
    y = np.nan_to_num(future.to_numpy())
    n = past.notna().to_numpy().sum(axis=1)
    pairs = n * (n - 1)
    num = (x.sum(1) * y.sum(1) - (x * y).sum(1)) / pairs
    den = (x.sum(1) ** 2 - (x * x).sum(1)) / pairs
    return pd.DataFrame({"num": num, "den": den}, index=past.index)


def estimate(trans, transform=demean):
    parts = [contributions(transform(p), transform(f)) for p, f in trans]
    total = sum(parts[1:], parts[0])
    return total["num"].sum() / total["den"].sum(), total


def drop_items(trans, items):
    return [(p[~p.index.isin(items)], f[~f.index.isin(items)]) for p, f in trans]


def group_of(item):
    div = item[:4] if item.startswith("CP") else item[:3]
    return GROUP_OF.get(div, div)


def combined(s1, s2):
    return (W1 * s1 + W2 * s2) / (W1 + W2)


def jackknife(t1, t2, fixed_means=False):
    groups = sorted({group_of(i) for t in (t1, t2) for i in t[0][0].index})
    reps = []
    if fixed_means:
        d1 = [(demean(p), demean(f)) for p, f in t1]
        d2 = [(demean(p), demean(f)) for p, f in t2]
    for g in groups:
        vals = []
        for t, d in ((t1, d1 if fixed_means else None), (t2, d2 if fixed_means else None)):
            src = d if fixed_means else t
            out = [i for i in src[0][0].index if group_of(i) == g]
            cut = drop_items(src, out)
            vals.append(estimate(cut, (lambda x: x) if fixed_means else demean)[0])
        reps.append(combined(*vals))
    reps = np.array(reps)
    G = len(reps)
    se = np.sqrt((G - 1) / G * ((reps - reps.mean()) ** 2).sum())
    return se, dict(zip(groups, reps.round(4).tolist()))


def top5(total):
    return total["den"].sort_values(ascending=False).head(5).index.tolist()


def forecast_errors(trans):
    """Střední kvadratická chyba: předpověď z minulého tempa ostatních zemí."""
    errs = {"trva": [], "zastavi": [], "napul": []}
    for past, future in trans:
        x, y = demean(past), demean(future)
        others_n = x.count(axis=1).to_numpy()[:, None] - 1
        xa = x.to_numpy()
        pred = (np.nansum(xa, axis=1)[:, None] - np.nan_to_num(xa)) / others_n
        pred = np.where(np.isnan(xa), np.nan, pred)
        ya = y.to_numpy()
        for name, k in (("trva", 1.0), ("zastavi", 0.0), ("napul", 0.5)):
            e = (ya - k * pred) ** 2
            errs[name].append(pd.DataFrame(e, index=y.index).mean(axis=1))
    return {k: float(pd.concat(v).mean()) for k, v in errs.items()}


def fastest_decile(trans):
    """Desetina nejrychleji zlevňujících v jedné zemi a co dělaly v ostatních."""
    own_past, other_past, other_future = [], [], []
    for past, future in trans:
        x, y = demean(past), demean(future)
        for geo in x.columns:
            col = x[geo].dropna()
            chosen = col.nsmallest(max(1, round(len(col) / 10))).index
            for item in chosen:
                own_past.append(col[item])
                other_past.append(x.loc[item].drop(geo).mean())
                other_future.append(y.loc[item].drop(geo).mean())
    return [float(np.mean(a)) for a in (own_past, other_past, other_future)]


def verdict(lo, hi):
    if lo > 0.5:
        return "Většina náskoku vydržela"
    if hi < 0.5:
        return "Většina náskoku zmizela"
    if lo > 0 and hi < Z:
        return "Mýlí se oba tábory"
    if lo > 0:
        return "Padlo jen úplné střídání vítězů"
    if hi < Z:
        return "Padlo jen stálé tempo"
    return "Nevíme"


def sensitivity(hicp_raw, ppi_raw, bounds1, bounds2, t1, t2, tot1, tot2):
    """Jiná čtení nejednoznačných míst plánu; hlavní číslo nemění."""
    out = {}
    # průměr země ze všech úplných řad, i těch jen v jedné zemi
    s = []
    for vals, bounds, shared in (
        (complete(select_hicp(hicp_raw)), bounds1, t1),
        (complete(select_ppi(ppi_raw), first=2000), bounds2, t2),
    ):
        items = shared[0][0].index
        trans = [(demean(p).loc[items], demean(f).loc[items]) for p, f in transitions(vals, bounds)]
        s.append(estimate(trans, lambda x: x)[0])
    out["prumer_ze_vsech_rad"] = {"S1": s[0], "S2": s[1], "S": combined(*s)}
    # každá dvojice zemí stejná váha (položky s více zeměmi váží víc)
    s = []
    for trans in (t1, t2):
        num = den = 0.0
        for past, future in trans:
            n = past.notna().sum(axis=1)
            c = contributions(demean(past), demean(future)).mul(n * (n - 1), axis=0)
            num, den = num + c["num"].sum(), den + c["den"].sum()
        s.append(num / den)
    out["vaha_podle_dvojic"] = {"S1": s[0], "S2": s[1], "S": combined(*s)}
    # pět nejsilnějších podle čitatele místo jmenovatele
    s = [
        estimate(drop_items(t, tot["num"].abs().sort_values(ascending=False).head(5).index))[0]
        for t, tot in ((t1, tot1), (t2, tot2))
    ]
    out["bez_top5_podle_citatele"] = {"S1": s[0], "S2": s[1], "S": combined(*s)}
    return out


def main():
    data = Path(sys.argv[1]).expanduser()
    hicp_raw = load(data / HICP_FILE, "coicop", "INX_A_AVG", r"CP\d{4}")
    ppi_raw = load(data / PPI_FILE, "nace_r2", "I21", r"[BCDE]\d{4}")
    B1, B2 = [1996, 2005, 2015, 2025], [2000, 2012, 2025]

    h = two_countries(complete(select_hicp(hicp_raw)))
    p = two_countries(complete(select_ppi(ppi_raw), first=2000))
    t1, t2 = transitions(h, B1), transitions(p, B2)
    s1, tot1 = estimate(t1)
    s2, tot2 = estimate(t2)
    S = combined(s1, s2)

    se, reps = jackknife(t1, t2)
    se_fix, _ = jackknife(t1, t2, fixed_means=True)
    lo, hi = S - MULT * se, S + MULT * se

    res = {
        "otisky": {f: hashlib.sha256((data / f).read_bytes()).hexdigest()[:16] for f in (HICP_FILE, PPI_FILE)},
        "rozsah": {
            "hicp_zemi": h.index.get_level_values("geo").nunique(),
            "hicp_polozek": h.index.get_level_values("item").nunique(),
            "hicp_rad": len(h),
            "ppi_zemi": p.index.get_level_values("geo").nunique(),
            "ppi_oboru": p.index.get_level_values("item").nunique(),
            "ppi_rad": len(p),
            "skupin": len(reps),
        },
        "S1": s1, "S2": s2, "S": S,
        "se": se, "interval": [lo, hi], "verdikt_interval": verdict(lo, hi),
        "se_pevne_prumery": se_fix,
        "interval_pevne_prumery": [S - MULT * se_fix, S + MULT * se_fix],
        "jackknife": reps,
    }

    def both(a, b):
        sa, sb = estimate(a)[0], estimate(b)[0]
        return {"S1": sa, "S2": sb, "S": combined(sa, sb)}

    checks = {}
    checks["tri_roky"] = both(transitions(h, B1, True), transitions(p, B2, True))
    # konec 2019: stejný vzorek jako hlavní výpočet, poslední období zkrácené
    checks["konec_2019"] = both(transitions(h, [1996, 2005, 2015, 2019]), transitions(p, [2000, 2012, 2019]))
    # konec 2019, úplnost vyžadovaná jen do 2019
    h19 = two_countries(complete(select_hicp(hicp_raw), last=2019))
    p19 = two_countries(complete(select_ppi(ppi_raw), last=2019, first=2000))
    checks["konec_2019_vlastni_vzorek"] = both(
        transitions(h19, [1996, 2005, 2015, 2019]), transitions(p19, [2000, 2012, 2019])
    )
    he = two_countries(complete(select_hicp(hicp_raw, electronics=True)))
    pe = two_countries(complete(select_ppi(ppi_raw, electronics=True), first=2000))
    checks["s_elektronikou"] = both(transitions(he, B1), transitions(pe, B2))

    goods = h[~h.index.get_level_values("item").isin(SERVICES)]
    checks["jen_zbozi"] = both(transitions(goods, B1), t2)
    checks["bez_polska"] = both(transitions(two_countries(h.drop("PL", level="geo")), B1), t2)

    for name, tot in (("top5_hicp", tot1), ("top5_ppi", tot2)):
        res[name] = {
            "polozky": top5(tot),
            "podil_jmenovatele": float(tot["den"].sort_values(ascending=False).head(5).sum() / tot["den"].sum()),
        }
    checks["bez_top5"] = both(drop_items(t1, top5(tot1)), drop_items(t2, top5(tot2)))

    r1, r2 = estimate(t1, rankify)[0], estimate(t2, rankify)[0]
    checks["poradi"] = {"S1": r1, "S2": r2, "S": combined(r1, r2)}

    def calm(vals, bounds):
        logs = np.log(vals)
        means = pd.concat(
            [((logs[b] - logs[a]) / (b - a)).groupby(level="geo").mean() for a, b in zip(bounds, bounds[1:])],
            axis=1,
        )
        hot = means[(np.expm1(means) > 0.05).any(axis=1)].index.tolist()
        return two_countries(vals[~vals.index.get_level_values("geo").isin(hot)]), hot

    hc, hot1 = calm(h, B1)
    pc, hot2 = calm(p, B2)
    checks["bez_drahych_zemi"] = both(transitions(hc, B1), transitions(pc, B2))
    res["drahe_zeme"] = [hot1, hot2]
    res["kontroly"] = checks
    res["chyba_predpovedi"] = {"hicp": forecast_errors(t1), "ppi": forecast_errors(t2)}
    res["desetina_hicp_ppi"] = [fastest_decile(t1), fastest_decile(t2)]
    res["jina_cteni"] = sensitivity(hicp_raw, ppi_raw, B1, B2, t1, t2, tot1, tot2)
    res["bez_zaveru"] = bool(
        abs(s1 - s2) > 0.5
        or abs(checks["tri_roky"]["S"] - S) > 0.25
        or abs(checks["konec_2019"]["S"] - S) > 0.25
    )
    print(json.dumps(res, ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main()
