"""Načte PISA 2018 a uloží data/zaci.parquet BEZ hodnot SCREADCOMP a SCREADDIFF.

Zakrytí: skryté škály čte jen skryte(). Ta vrátí příznak „vyplněno“ a rozptyl za celou zemi.
Soubor, ze kterého čte, větev losu neobsahuje (ta je až v kognitivním souboru).
Jednotlivé otázky ST161 se nenačítají vůbec.
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadstat

DATA = Path(__file__).resolve().parent.parent / "data"
QQQ = DATA / "sav" / "CY07_MSU_STU_QQQ.sav"
COG = DATA / "sav" / "CY07_MSU_STU_COG.sav"
SKRYTE = ["SCREADCOMP", "SCREADDIFF"]
OTEVRENE = ["ESCS", "HISEI", "PAREDINT", "HOMEPOS", "PISADIFF", "JOYREAD"]
KOD_CHYBI = 9_999_990  # 9999995–9999999 = kódy chybějících hodnot
# Nepatří mezi 244 úloh přílohy A technické zprávy: izraelské sešity, dílčí řádky R219Q01 a vyřazená R563Q12.
MIMO = {"CR083Q01S", "CR083Q02S", "CR083Q03S", "CR083Q04S", "CR442Q07S", "DR442Q02C", "DR442Q03C", "DR442Q05C", "DR442Q06C",
        "DR219Q01AC", "DR219Q01BC", "DR219Q01CC", "DR219Q01DC", "DR563Q12C"}


def skryte() -> pd.DataFrame:
    d, _ = pyreadstat.read_sav(str(QQQ), usecols=["CNT", "CNTSTUID", *SKRYTE])
    out = d[["CNTSTUID"]].copy()
    rozptyl = []
    for c in SKRYTE:
        x = d.pop(c)
        x = x.where(x < KOD_CHYBI)
        out[c + "_vyplneno"] = x.notna()
        g = x.groupby(d["CNT"])
        rozptyl.append(pd.DataFrame({"skala": c, "n": g.count(), "rozptyl": g.var()}))
        del x, g
    pd.concat(rozptyl).reset_index().to_csv(DATA / "rozptyl_zemi.csv", index=False)
    return out


def main() -> None:
    maska = skryte()
    q, _ = pyreadstat.read_sav(
        str(QQQ),
        usecols=["CNT", "CNTSCHID", "CNTSTUID", "ADMINMODE", "BOOKID", "ST004D01T", "SENWT", "W_FSTUWT", *OTEVRENE],
    )
    for c in OTEVRENE:
        q[c] = q[c].where(q[c] < (KOD_CHYBI if c not in ("HISEI", "PAREDINT") else 95))
    assert (maska["CNTSTUID"].to_numpy() == q["CNTSTUID"].to_numpy()).all()
    q = q.join(maska.drop(columns="CNTSTUID"))

    _, m = pyreadstat.read_sav(str(COG), metadataonly=True)
    # Bodované čtenářské úlohy; bez testu plynulosti (CR590) a bez dílčích řádků složených úloh (…SA, …SB).
    ulohy = [c for c in m.column_names if re.fullmatch(r"[CD]R\d{3}Q\d+[A-E]?[SC]", c) and not c.startswith("CR590") and c not in MIMO]
    assert len(ulohy) == 244, len(ulohy)
    los = ["RDESIGN", "RCORE_TEST", "RCORE_PERF", "RS1_TEST", "RS1_LEV", "RS2_TEST", "RS2_LEV"]
    k, _ = pyreadstat.read_sav(str(COG), usecols=["CNTSTUID", *los, *ulohy], user_missing=True)
    u = k[ulohy].to_numpy("float32", copy=True)
    print("čtenářských úloh:", len(ulohy), "| hodnoty:", {v: int((u == v).sum()) for v in np.unique(u[~np.isnan(u)])})
    # Dvě úlohy mají dvouciferné kódy: 11–13 = částečně, 21 = plně, 96–99 = jako 6–9.
    for kod, novy in {11: 1, 12: 1, 13: 1, 21: 2, 96: 6, 97: 7, 98: 8, 99: 9}.items():
        u[u == kod] = novy
    # 0/1/2 body, 6 nedosaženo, 7 netýká se, 8 neplatné, 9 bez odpovědi, prázdné = úlohu nedostal
    body = np.where(u <= 2, u, np.nan)
    maximum = np.nanmax(body, axis=0)
    print("úloh se dvěma body:", int((maximum == 2).sum()))
    podil = body / maximum
    videl = (u <= 2) | (u == 8) | (u == 9)
    nedosah = u == 6
    soucet = np.nansum(podil, axis=1)
    k = k[["CNTSTUID", *los]].copy()
    k["ulohy_videl"] = videl.sum(1)
    k["ulohy_nedosazene"] = nedosah.sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        k["uspech"] = 100 * soucet / videl.sum(1)  # vynechané = 0, nedosažené se nepočítají
        k["uspech_vse"] = 100 * soucet / (videl | nedosah).sum(1)  # i nedosažené = 0
        zodp = (u <= 2).sum(1)
        k["uspech_zodpovezene"] = 100 * soucet / zodp
    z = q.merge(k, on="CNTSTUID", how="left", validate="1:1")
    z.to_parquet(DATA / "zaci.parquet")
    print("žáků:", len(z), "| sloupce:", list(z.columns))


if __name__ == "__main__":
    main()
