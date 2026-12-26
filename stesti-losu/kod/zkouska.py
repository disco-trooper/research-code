"""Zkouška proveditelnosti: uv run python kod/zkouska.py
Skutečný los se tu spojuje jen s údaji známými před turnajem. Síla a umělé světy berou výhradně nové losy.
"""
import csv
import json

import numpy as np
import polars as pl

import data as dt
import jadro as j
from priprava import hral, klice, pocet_v_okne, priprav


def t_dvakrat(L, W, x, pid, vyb) -> dict:
    """t sklonu údaje x na štěstí: z nových losů a z chyb po hráčích."""
    r = x[vyb] - x[vyb].mean()
    b = j.sklon(L[vyb], r)
    return {"losy": b / j.sklony(W, r, None if vyb.all() else vyb).std(), "hráči": b / j.chyba_po_hracich(L[vyb], r, pid[vyb])}


def brana(vst: dict) -> dict:
    """Kontroly losu z PLAN.md, které nepotřebují nic, co se stalo po turnaji."""
    v, L, W = vst["v"], vst["skut"]["celek"], vst["nove"]["celek"]
    pid = v["pid"].to_numpy()
    rok = v["day"].cast(pl.Int32).cast(pl.Date).dt.year().to_numpy()
    prumery = {"celek": np.ones(len(v), bool)} | {f"{a}–{a + 2}": (rok >= a) & (rok < a + 3) for a in range(1993, 2022, 3)}
    out = {"průměrné štěstí": {}, "údaje před losem": {}, "porušeno": []}
    for jm, q in prumery.items():
        if not q.any():
            continue
        m, nahoda = L[q].mean(), np.concatenate([np.asarray(W[a: a + 200][:, q], float).mean(1) for a in range(0, len(W), 200)])
        t = {"průměr": float(m), "řádků": int(q.sum()), "losy": float(m / nahoda.std()), "prostě": float(m / L[q].std() * q.sum() ** 0.5)}
        out["průměrné štěstí"][jm] = t
        if max(abs(t["losy"]), abs(t["prostě"])) > (3 if jm == "celek" else 4):
            out["porušeno"].append(f"průměrné štěstí {jm}")
    G = lambda c: v[c].to_numpy().astype(float)
    ev = np.sort(klice(vst["ucasti"]["pid"], vst["ucasti"]["day"]))
    udaje = {"věk": G("age"), "chybějící žebříček": np.isnan(G("rank")) * 1.0, "pořadí (ln)": np.log(G("rank")), "Elo": G("elo"), "zkušenost (ln)": np.log1p(G("n")),
             "turnaje v minulém roce": pocet_v_okne(ev, v, -365, -1) * 1.0, "hrál v minulém roce": hral(vst, 0) * 1.0,
             "kvalifikant": (v["entry"] == "Q").to_numpy() * 1.0, "volná karta": (v["entry"] == "WC").to_numpy() * 1.0, "pořadí turnaje": G("k")}
    for jm, x in udaje.items():
        t = {k: float(a) for k, a in t_dvakrat(L, W, x, pid, np.isfinite(x)).items()}
        out["údaje před losem"][jm] = t
        if max(map(abs, t.values())) > 3.5:
            out["porušeno"].append(f"údaj před losem: {jm}")
    return out


def sila(vst: dict) -> dict:
    """Chyba a poznatelný účinek výhradně z nových losů."""
    v, W = vst["v"], vst["nove"]
    muz, bez = (v["sex"] == "M").to_numpy(), v["rank"].is_null().to_numpy()
    y = hral(vst, 5).astype(float)
    out = {}
    for jm, (mira, q) in {"celý pavouk": ("celek", None), "jen první kolo": ("prvni", None), "muži": ("celek", muz), "ženy": ("celek", ~muz),
                          "bez žebříčku": ("celek", bez), "turnaje bez náhradníků": ("celek", ~v["s_nahradnikem"].to_numpy())}.items():
        qq = np.ones(len(v), bool) if q is None else q
        ch = float(j.sklony(W[mira], j.zbytek(y[qq], j.baze(v.filter(pl.Series(qq)), vst["stred"][qq])), q).std())
        out[jm] = {"řádků": int(qq.sum()), "hráčů": v.filter(pl.Series(qq))["pid"].n_unique(), "běžně": float(y[qq].mean()), "chyba": ch, "poznatelné": 2.8 * ch}
    return out


def umele_svety(vst: dict, svetu: int = 200, ucinky=(0, 0.01, 0.015, 0.02, 0.03, -0.02)) -> dict:
    """Za skutečný los se vezme některý nový, do výsledku se vloží známý účinek a projde celé pravidlo."""
    v, W = vst["v"], vst["nove"]["celek"]
    U, y0 = j.baze(v, vst["stred"]), hral(vst, 5)
    rng = np.random.default_rng(j.SEMINKO)
    p1, out = y0.mean(), {}
    for ef in ucinky:
        ktere = rng.choice(len(W), svetu, replace=False)
        R = np.empty((len(v), svetu))
        for i, k in enumerate(ktere):
            d = ef * np.asarray(W[k], float)
            los = rng.random(len(v))
            y = np.where(y0, los >= np.maximum(-d, 0) / p1, los < np.maximum(d, 0) / (1 - p1))
            R[:, i] = j.zbytek(y.astype(float), U)
        nahoda = j.sklony(W, R)
        pocty: dict[str, int] = {}
        cisla = []
        for i, k in enumerate(ktere):
            q = np.quantile(np.delete(nahoda[:, i], k), [0.025, 0.975])
            b = nahoda[k, i]
            cisla.append(b)
            z = j.zaver({"od": b - q[1], "do": b - q[0]}).split(",")[0]
            pocty[z] = pocty.get(z, 0) + 1
        out[f"{100 * ef:+.1f}"] = {"průměr čísla": float(np.mean(cisla))} | {k: n / svetu for k, n in sorted(pocty.items())}
    return out


def shoda(vst: dict) -> dict:
    """Porovnání s druhým programem (druhy.py)."""
    f = vst["koren"] / "data/druhy.csv"
    if not f.exists():
        return {}
    druhy = {(r["tid"], int(r["pid"]) + (dt.ZENY if r["sex"] == "W" else 0)): float(r["prvni"]) for r in csv.DictReader(f.open())}
    prvni = dict(zip(zip(vst["v"]["tourney_id"], vst["v"]["pid"]), vst["skut"]["prvni"]))
    oba = druhy.keys() & prvni.keys()
    roz = np.abs([druhy[k] - prvni[k] for k in oba])
    out = {"řádků zde": len(prvni), "řádků druhý": len(druhy), "jen v jednom": len(druhy.keys() ^ prvni.keys()), "podíl rozdílu nad 0,01": float((roz > 0.01).mean()), "největší rozdíl": float(roz.max())}
    g = vst["koren"] / "data/druhy_celek.csv"
    celek = dict(zip(zip(vst["v"]["tourney_id"], vst["v"]["pid"]), vst["skut"]["celek"]))
    p = np.array([(float(r["celek"]), celek[k]) for r in csv.DictReader(g.open()) if (k := (r["tid"], int(r["pid"]) + (dt.ZENY if r["sex"] == "W" else 0))) in celek])
    return out | {"celý pavouk: řádků": len(p), "celý pavouk: korelace": float(np.corrcoef(p.T)[0, 1]), "celý pavouk: střední rozdíl": float(np.abs(p[:, 0] - p[:, 1]).mean())}


def main():
    vst = priprav()
    v, L = vst["v"], vst["skut"]["celek"]
    U = j.baze(v, vst["stred"])
    out = {"počty": vst["pocty"] | {"hráčů": v["pid"].n_unique(), "losů": v.select(pl.struct("sex", "tourney_id").n_unique()).item(), "žen": float((v["sex"] == "W").mean())},
           "kolísání štěstí": {"skutečný los": float(L.std()), "nové losy": float(np.asarray(vst["nove"]["celek"][:200]).std())},
           "výhry v tomtéž turnaji na jednu výhru štěstí": j.sklon(L, j.zbytek(v["vyhry"].to_numpy().astype(float), U)),
           "brána": brana(vst), "shoda programů": shoda(vst), "síla": sila(vst), "umělé světy": umele_svety(vst)}
    (dt.KOREN / "vysledky/zkouska.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
