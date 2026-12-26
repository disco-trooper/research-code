"""Zkouška podle PLAN.md (5 kroků). Hlavní výpočet tu záměrně není.

Hodnoty SCREADCOMP ani SCREADDIFF tento skript nemá k dispozici, jen příznak „vyplněno“ a rozptyl za celou zemi.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

KOREN = Path(__file__).resolve().parent.parent
PRAVIDLO = {1: 10.0, 2: 50.0, 3: 90.0}  # % těžké větve podle výkonu v úvodu
CTENI_PRVNI = {f for a in (1, 13, 25, 37, 49, 61) for f in range(a, a + 6)}  # OECD, kap. 2, obr. 2.5
PUVOD = ["ESCS", "PAREDINT", "HISEI", "HOMEPOS"]
OPAKOVANI, SEED = 1000, 20261224


def odhad(d: pd.DataFrame, y: str, vaha: str | None = None) -> dict:
    """Rozdíl těžká − lehká uvnitř buněk (pevné efekty); chyba shlukovaná po školách."""
    d = d[["bunka", "tezka", "CNTSCHID", y] + ([vaha] if vaha else [])].dropna()
    w = d[vaha].to_numpy() if vaha else np.ones(len(d))
    b = pd.factorize(d["bunka"])[0]
    sw = np.bincount(b, w)
    center = lambda x: x - (np.bincount(b, w * x) / sw)[b]
    t, v = center(d["tezka"].to_numpy(float)), center(d[y].to_numpy(float))
    jm = (w * t * t).sum()
    tau = (w * t * v).sum() / jm
    skoly = np.bincount(pd.factorize(d["CNTSCHID"])[0], w * t * (v - tau * t))
    return {"rozdil": float(tau), "chyba": float(np.sqrt((skoly**2).sum()) / jm), "n": len(d)}


def v_sd_zeme(d: pd.DataFrame, c: str) -> pd.Series:
    g = d.groupby("CNT")[c]
    return (d[c] - g.transform("mean")) / g.transform("std")


def main() -> None:
    z = pd.read_parquet(KOREN / "data" / "zaci.parquet")
    assert not {"SCREADCOMP", "SCREADDIFF"} & set(z.columns), "skryté hodnoty nesmějí být v datech"
    r: dict = {}

    # --- vzorek
    pc = z[(z["ADMINMODE"] == 2) & (z["BOOKID"] <= 72)].copy()
    pc["prvni_vetev"] = np.where(pc["RDESIGN"] == 1, pc["RS1_LEV"], np.where(pc["RDESIGN"] == 2, pc["RS2_LEV"], 0))
    ma_vetev, ma_vykon = pc["prvni_vetev"].isin([1, 2]), pc["RCORE_PERF"].isin([1, 2, 3])
    r["vzorek"] = {
        "zaku_celkem": len(z), "na_pocitaci_bez_UH": len(pc),
        "s_prvni_vetvi": int(ma_vetev.sum()), "s_vetvi_bez_vykonu": int((ma_vetev & ~ma_vykon).sum()),
        "s_vykonem_bez_vetve": int((~ma_vetev & ma_vykon).sum()),
        "zeme_bez_vykonu_%": (100 * (~ma_vykon[ma_vetev]).groupby(pc["CNT"][ma_vetev]).mean()).round(1).nlargest(8).to_dict(),
    }
    d = pc[ma_vetev & ma_vykon].copy()
    d["tezka"] = (d["prvni_vetev"] == 2).astype(float)
    d["cteni_prvni"] = d["BOOKID"].astype(int).isin(CTENI_PRVNI)
    d["bunka"] = d.groupby(["CNT", "RCORE_TEST", "RCORE_PERF", "RDESIGN"]).ngroup()
    r["vzorek"] |= {"v_analyze": len(d), "zemi": int(d["CNT"].nunique()), "bunek": int(d["bunka"].nunique()),
                    "podil_cteni_prvni_%": 100 * d["cteni_prvni"].mean()}
    podskupiny = {"vse": d.index == d.index, "varianta A": d["RDESIGN"] == 1, "varianta B": d["RDESIGN"] == 2,
                  "čtení v 1. hodině": d["cteni_prvni"], "čtení ve 2. hodině": ~d["cteni_prvni"],
                  "slabí": d["RCORE_PERF"] == 1, "střední": d["RCORE_PERF"] == 2, "silní": d["RCORE_PERF"] == 3}
    po = lambda y: {k: odhad(d[m], y) for k, m in podskupiny.items()}

    # --- 1. los a původ
    p = d.groupby(["RDESIGN", "RCORE_PERF"])["tezka"].agg(["mean", "size"]).reset_index()
    p["tezka_%"] = 100 * p["mean"]
    p["odchylka_b"] = p["tezka_%"] - p["RCORE_PERF"].map(PRAVIDLO)
    c = d.groupby(["CNT", "RDESIGN", "RCORE_PERF"])["tezka"].agg(["mean", "size"]).reset_index()
    pr = c["RCORE_PERF"].map(PRAVIDLO) / 100
    c["z"] = (c["mean"] - pr) / np.sqrt(pr * (1 - pr) / c["size"])
    ct = d.groupby(["RDESIGN", "RCORE_TEST", "RCORE_PERF"])["tezka"].mean().reset_index()
    ct["o"] = 100 * ct["tezka"] - ct["RCORE_PERF"].map(PRAVIDLO)
    r["1_los"] = {"podily": p[["RDESIGN", "RCORE_PERF", "size", "tezka_%", "odchylka_b"]].to_dict("records"),
                  "nejvetsi_odchylka_b": float(p["odchylka_b"].abs().max()),
                  "nejvetsi_odchylka_podle_uvodni_casti_b": float(ct["o"].abs().max()),
                  "zeme_x_varianta_x_vykon": len(c), "z nich |z|>3": int((c["z"].abs() > 3).sum()),
                  "rozptyl_z (cekano 1)": float(c["z"].var()),
                  "nejvetsi |z|": c.loc[c["z"].abs().nlargest(5).index].to_dict("records")}
    for x in [*PUVOD, "PISADIFF", "JOYREAD"]:
        d[x + "_sd"] = v_sd_zeme(d, x)
    d["divka"] = (d["ST004D01T"] == 1).astype(float).where(d["ST004D01T"].isin([1, 2]))
    r["1_puvod_SD"] = {x: po(x + "_sd") for x in PUVOD} | {"dívka (podíl)": po("divka")}

    # --- 2. úspěšnost a vnímaná obtížnost
    r["2_uspesnost_b"] = {x: po(x) for x in ["uspech", "uspech_vse", "uspech_zodpovezene"]}
    r["2_nedosazene_ulohy"] = odhad(d, "ulohy_nedosazene")
    r["2_PISADIFF_SD"] = po("PISADIFF_sd")
    zadana = d.groupby("CNT")["SCREADCOMP_vyplneno"].transform("any")
    r["2_PISADIFF_kontroly"] = {
        "korelace s úspěšností (čekáno záporná)": float(d["PISADIFF_sd"].corr(d["uspech"])),
        "země = 1": odhad(d, "PISADIFF_sd", "SENWT"), "váhy žáků OECD": odhad(d, "PISADIFF_sd", "W_FSTUWT"),
        "bez Emirátů": odhad(d[d["CNT"] != "ARE"], "PISADIFF_sd"),
        "jen země se SCREADCOMP": odhad(d[zadana], "PISADIFF_sd"),
        "varianta A, střední": odhad(d[(d["RDESIGN"] == 1) & (d["RCORE_PERF"] == 2)], "PISADIFF_sd"),
    }
    r["2_uspesnost_kontroly"] = {"země = 1": odhad(d, "uspech", "SENWT"), "bez Emirátů": odhad(d[d["CNT"] != "ARE"], "uspech")}

    # --- 3. chybějící dotazníky (jen země, kde se škála vůbec zadávala)
    r["3_chybi_b"] = {}
    for s in ["SCREADCOMP", "SCREADDIFF"]:
        zadano = d.groupby("CNT")[s + "_vyplneno"].transform("any")
        d["chybi_" + s] = (100.0 * ~d[s + "_vyplneno"]).where(zadano)
        r["3_chybi_b"][s] = {"podil_%": float(d["chybi_" + s].mean()),
                             "zeme_bez_skaly": sorted(d.loc[~zadano, "CNT"].unique()), "rozdil": po("chybi_" + s)}
    d["chybi_cely"] = 100.0 * d[[*PUVOD, "PISADIFF", "JOYREAD"]].isna().all(axis=1)
    r["3_chybi_b"]["celý dotazník"] = {"podil_%": float(d["chybi_cely"].mean()), "rozdil": po("chybi_cely")}

    # --- 4. chyba odhadu na přeházeném losu
    # Skryté hodnoty nahrazují: (a) náhodná čísla s rozptylem škály v dané zemi, (b) JOYREAD téhož dotazníku.
    rng = np.random.default_rng(SEED)
    roz = pd.read_csv(KOREN / "data" / "rozptyl_zemi.csv")
    r["4_rozptyl"] = {s: {"zemi": int((g["n"] > 0).sum()), "SD_min": float(g["rozptyl"].min() ** .5),
                          "SD_median": float(g["rozptyl"].median() ** .5), "SD_max": float(g["rozptyl"].max() ** .5)}
                      for s, g in roz.groupby("skala")}
    roz_zeme = roz[roz["skala"] == "SCREADCOMP"].set_index("CNT")["rozptyl"]
    e = d[d["SCREADCOMP_vyplneno"]].sort_values("bunka", kind="stable").reset_index(drop=True)
    sd = np.sqrt(e["CNT"].map(roz_zeme).to_numpy())
    sd_spol = float(np.sqrt((sd**2).mean()))  # jedna společná SD, v ní je měřen celý výsledek
    b = e["bunka"].to_numpy()
    b = pd.factorize(b)[0]
    T = e["tezka"].to_numpy()
    prvni = e["cteni_prvni"].to_numpy()
    y_um = rng.standard_normal(len(e)) * sd / sd_spol
    y_joy = e["JOYREAD_sd"].to_numpy()
    skup = {"vse": np.ones(len(e), bool), "1. hodina": prvni, "2. hodina": ~prvni, "varianta A": (e["RDESIGN"] == 1).to_numpy()}
    vahy = {"žák = 1": np.ones(len(e)), "země = 1": e["SENWT"].to_numpy()}

    def pripravit(m: np.ndarray, w: np.ndarray, y: np.ndarray):
        w = np.where(m & ~np.isnan(y), w, 0.0)
        sw = np.bincount(b, w)
        sw[sw == 0] = 1
        y0 = np.nan_to_num(y)
        return w, sw, w * (y0 - (np.bincount(b, w * y0) / sw)[b])

    def tau(t: np.ndarray, w, sw, wy) -> float:
        s1 = np.bincount(b, w * t)
        return float(t @ wy / (w @ (t * t) - (s1 * s1 / sw).sum()))

    ulohy = {(ny, nv, ns): pripravit(m, w, y) for ny, y in {"umělá": y_um, "JOYREAD": y_joy}.items()
             for nv, w in vahy.items() for ns, m in skup.items()}
    vys = {k: np.empty(OPAKOVANI) for k in ulohy}
    for i in range(OPAKOVANI):
        t = T[np.argsort(b + rng.random(len(b)))]  # náhodné pořadí uvnitř buněk
        for k, u in ulohy.items():
            vys[k][i] = tau(t, *u)
    r["4_chyba_SD"] = {ny: {nv: {ns: float(vys[ny, nv, ns].std(ddof=1)) for ns in skup}
                            | {"rozdíl hodin": float((vys[ny, nv, "1. hodina"] - vys[ny, nv, "2. hodina"]).std(ddof=1))}
                            for nv in vahy} for ny in ("umělá", "JOYREAD")}
    r["4_vyplnenych"] = {ns: int(m.sum()) for ns, m in skup.items()}

    # --- 5. vložený efekt 0,03 SD v umělých datech (skutečný los, umělé odpovědi závislé na výkonu v úvodu)
    w, sw, _ = pripravit(skup["vse"], vahy["žák = 1"], y_um)
    vykon = 0.4 * (e["RCORE_PERF"].to_numpy() - 2)
    ch = r["4_chyba_SD"]["umělá"]["žák = 1"]
    vysl = {ef: {ns: [] for ns in ("vse", "1. hodina", "2. hodina")} for ef in (0.03, 0.0)}
    naivni = []
    for _ in range(500):
        sum_ = rng.standard_normal(len(e)) * sd / sd_spol
        for ef in vysl:
            y = sum_ + vykon + ef * T
            for ns in vysl[ef]:
                vysl[ef][ns].append(tau(T, *pripravit(skup[ns], vahy["žák = 1"], y)))
            if ef:
                naivni.append(y[T == 1].mean() - y[T == 0].mean())
    r["5_vlozeny_efekt"] = {"bez_bunek_vyjde": float(np.mean(naivni))}
    for ns in ("vse", "1. hodina", "2. hodina"):
        a, n = np.array(vysl[0.03][ns]), np.array(vysl[0.0][ns])
        r["5_vlozeny_efekt"][ns] = {
            "prumer": float(a.mean()), "SD": float(a.std(ddof=1)), "nalezeno_%": float(100 * (np.abs(a) > 1.96 * ch[ns]).mean()),
            "planý_nález_při_nule_%": float(100 * (np.abs(n) > 1.96 * ch[ns]).mean()),
            "při_nule_celý_95%_interval_v_±0,02_%": float(100 * (np.abs(n) + 1.96 * ch[ns] < 0.02).mean())}

    # --- verdikty
    puv = max(abs(r["1_puvod_SD"][x]["vse"]["rozdil"]) for x in PUVOD)
    r["verdikty"] = {
        "podíly losu: odchylka > 2 b": [r["1_los"]["nejvetsi_odchylka_b"], bool(r["1_los"]["nejvetsi_odchylka_b"] <= 2)],
        "původ: rozdíl > 0,05 SD": [puv, bool(puv <= .05)],
        "úspěšnost: |rozdíl| < 8 b": [r["2_uspesnost_b"]["uspech"]["vse"]["rozdil"], bool(-r["2_uspesnost_b"]["uspech"]["vse"]["rozdil"] >= 8)],
        "PISADIFF: |rozdíl| < 0,05 SD": [r["2_PISADIFF_SD"]["vse"]["rozdil"], bool(r["2_PISADIFF_SD"]["vse"]["rozdil"] >= .05)],
        "chybějící: |rozdíl| > 1 b": [r["3_chybi_b"]["SCREADCOMP"]["rozdil"]["vse"]["rozdil"], bool(abs(r["3_chybi_b"]["SCREADCOMP"]["rozdil"]["vse"]["rozdil"]) <= 1)],
        "chyba > 0,010 SD": [ch["vse"], bool(ch["vse"] <= .010)],
    }
    r = json.loads(json.dumps(r, default=float), parse_float=lambda x: round(float(x), 4))
    out = KOREN / "vysledky"
    out.mkdir(exist_ok=True)
    (out / "zkouska.json").write_text(json.dumps(r, ensure_ascii=False, indent=1, default=float))
    print(json.dumps(r, ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main()
