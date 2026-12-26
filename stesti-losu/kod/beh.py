"""Ostrý běh studie. Spustit až po schválení oponentem: uv run python kod/beh.py --ostry
Nanečisto (místo skutečného losu první z nových, výsledek nic neznamená): uv run python kod/beh.py --nanecisto

Každý krok se ukládá do vysledky/ostry/<krok>.json, po přerušení se hotové kroky přeskočí.
"""
import json
import sys
from pathlib import Path

import numpy as np
import polars as pl

import data as dt
import jadro as j
from priprava import MEZE_LET, hral, klice, pocet_v_okne, priprav
from zkouska import brana


def v_zebricku(vst: dict, do_mista: int, z: pl.DataFrame) -> np.ndarray:
    z = z.filter(pl.col("rank") <= do_mista)
    return pocet_v_okne(np.sort(klice(z["pid"], z["day"])), vst["v"], MEZE_LET[4] + 1, MEZE_LET[5]) > 0


def hraje_dobre(vst: dict) -> np.ndarray:
    """Hraje v 5. roce a Elo po poslední hlavní soutěži okna je nad mediánem hráčů téhož pohlaví a kalendářního roku."""
    u = vst["ucasti"].sort("pid", "day", "tourney_id").with_columns(rok=pl.col("day").cast(pl.Int32).cast(pl.Date).dt.year())
    med = u.group_by("sex", "rok", "pid", maintain_order=True).agg(pl.col("elo_po").last()).group_by("sex", "rok").agg(med=pl.col("elo_po").median())
    u = u.join(med, on=["sex", "rok"], how="left", maintain_order="left")
    posledni = np.searchsorted(klice(u["pid"], u["day"]), klice(vst["v"]["pid"], vst["v"]["day"]) + MEZE_LET[5], "right") - 1
    return hral(vst, 5) & (u["elo_po"] > u["med"]).to_numpy()[posledni]


def kroky(vst: dict) -> dict:
    v, L, W = vst["v"], vst["skut"], vst["nove"]
    odhad = lambda y, vyb=None, mira="celek": j.odhad(y, v, vst["stred"], L[mira], W[mira], vyb)
    rok5 = lambda: hral(vst, 5)
    zeb = lambda: dt.zebricky(vst["koren"] / "data/surova")
    muz, bez = (v["sex"] == "M").to_numpy(), v["rank"].is_null().to_numpy()

    def bezna():
        U, w, r = j.baze(v, vst["stred"]), v["vyhry"].to_numpy().astype(float), rok5().astype(float)
        w, r = j.zbytek(w, U), j.zbytek(r, U)
        ch = j.chyba_po_hracich(w, r, v["pid"].to_numpy())
        return {"číslo": j.sklon(w, r), "od": j.sklon(w, r) - 1.96 * ch, "do": j.sklon(w, r) + 1.96 * ch}

    return {
        "kontrola rok před": lambda: odhad(hral(vst, 0)),
        "hlavní": lambda: odhad(rok5()),
        **{f"rok {a}" + (" (body ještě platí)" if a == 1 else ""): (lambda a=a: odhad(hral(vst, a))) for a in range(1, 5)},
        "první 500 v 5. roce": lambda: odhad(v_zebricku(vst, 500, zeb())),
        "první 250 v 5. roce": lambda: odhad(v_zebricku(vst, 250, zeb())),
        "bez žebříčku": lambda: odhad(rok5(), bez),
        "muži": lambda: odhad(rok5(), muz),
        "ženy": lambda: odhad(rok5(), ~muz),
        "jen první kolo": lambda: odhad(rok5(), None, "prvni"),
        "turnaje bez náhradníků": lambda: odhad(rok5(), ~v["s_nahradnikem"].to_numpy()),
        "hraje dobře v 5. roce": lambda: odhad(hraje_dobre(vst)),
        "běžná souvislost jedné výhry": bezna,
    }


def uloz(f: Path, x) -> None:
    t = f.with_suffix(".tmp")
    t.write_text(json.dumps(x, ensure_ascii=False, indent=1))
    t.rename(f)


def spust(vst: dict, cil: Path) -> dict:
    cil.mkdir(parents=True, exist_ok=True)
    b = brana(vst)
    uloz(cil / "brana.json", b)
    if b["porušeno"]:
        raise SystemExit("Zastaveno před hlavním výpočtem: " + "; ".join(b["porušeno"]))
    vysl = {}
    for jm, f in kroky(vst).items():
        soubor = cil / (jm.replace(" ", "_").replace("(", "").replace(")", "").replace(".", "") + ".json")
        if not soubor.exists():
            uloz(soubor, f())
        vysl[jm] = json.loads(soubor.read_text())
    h = vysl["hlavní"]
    b = vysl["běžná souvislost jedné výhry"]["číslo"]
    vysl["závěr"] = {"závěr": j.zaver(h, vysl["kontrola rok před"]), "věta": j.veta(h, vysl["kontrola rok před"], b), "bodů": [round(100 * h[k], 2) for k in ("číslo", "od", "do")],
                     "procent běžné souvislosti, interval": [round(100 * h[k] / b, 1) for k in ("od", "do")]}
    uloz(cil / "zaver.json", vysl["závěr"])
    return vysl


def nanecisto(vst: dict) -> dict:
    """Skutečný los nahradí prvním z nových a ten z nových vyřadí."""
    return vst | {"skut": {k: np.asarray(w[0], float) for k, w in vst["nove"].items()}, "nove": {k: w[1:] for k, w in vst["nove"].items()}}


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("--ostry", "--nanecisto"):
        sys.exit(__doc__)
    vst = priprav()
    ostry = sys.argv[1] == "--ostry"
    v = spust(vst if ostry else nanecisto(vst), dt.KOREN / ("vysledky/ostry" if ostry else "data/nanecisto"))
    print(json.dumps(v["závěr"], ensure_ascii=False))


if __name__ == "__main__":
    main()
