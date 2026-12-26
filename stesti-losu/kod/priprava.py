"""Společný vstup zkoušky a ostrého běhu: kontrola součtů, výběr a losy. Uloží do data/ a příště jen načte."""
import hashlib
import json
from pathlib import Path

import numpy as np
import polars as pl

import data as dt
import jadro as j

MEZE_LET = [0, 365, 730, 1095, 1461, 1826]  # rok a = dny (MEZE_LET[a-1], MEZE_LET[a]] po začátku turnaje


def over_soucty(koren: Path) -> None:
    for radek in (koren / "soucty.sha256").read_text().splitlines():
        soucet, jm = radek.split(maxsplit=1)
        if hashlib.sha256((koren / "data/surova" / jm).read_bytes()).hexdigest() != soucet:
            raise SystemExit(f"Soubor {jm} se liší od zmrazené verze.")


def priprav(koren: Path = dt.KOREN, novych: int = j.NOVYCH, blok: int = 1000) -> dict:
    D = koren / "data"
    if not (D / "pocty.json").exists():
        over_soucty(koren)
        d = dt.pridej_elo(dt.nacti_zapasy(D / "surova"))
        u = dt.ucasti(d)
        pole, duvody = dt.pavouky(d)
        pole, pocty = dt.vyber(pole, u)
        u.write_parquet(D / "ucasti.parquet")
        pole.write_parquet(D / "pole.parquet")
        (D / "pocty.json").write_text(json.dumps(duvody | pocty, ensure_ascii=False))
    pole = pl.read_parquet(D / "pole.parquet")
    j.spocti_losy(pole, D / "losy", blok, novych)
    s = np.load(D / "losy/skutecne.npz")
    v = pole.filter("v")
    assert len(v) == len(s["stred"])
    return {"v": v, "stred": s["stred"], "skut": {k: s[k] for k in ("celek", "prvni")},
            "nove": {k: np.load(D / f"losy/nove_{k}.npy", mmap_mode="r") for k in ("celek", "prvni")},
            "ucasti": pl.read_parquet(D / "ucasti.parquet"), "pocty": json.loads((D / "pocty.json").read_text()), "koren": koren}


def klice(pid, day) -> np.ndarray:
    return np.asarray(pid, np.int64) * 10**6 + np.asarray(day, np.int64)


def pocet_v_okne(udalosti: np.ndarray, v: pl.DataFrame, od: int, do: int) -> np.ndarray:
    """Kolik událostí (seřazené klíče) má hráč od `od` do `do` dní po začátku turnaje, včetně obou krajů."""
    z = klice(v["pid"], v["day"])
    return np.searchsorted(udalosti, z + do, "right") - np.searchsorted(udalosti, z + od, "left")


def hral(vst: dict, rok: int) -> np.ndarray:
    """Hrál hlavní soutěž v roce `rok` po turnaji; rok 0 = rok před turnajem."""
    ev = klice(vst["ucasti"]["pid"], vst["ucasti"]["day"])
    od, do = (-365, -1) if rok == 0 else (MEZE_LET[rok - 1] + 1, MEZE_LET[rok])
    return pocet_v_okne(np.sort(ev), vst["v"], od, do) > 0
