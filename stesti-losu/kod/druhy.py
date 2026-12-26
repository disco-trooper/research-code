"""Druhý, samostatně napsaný program pro výběr a štěstí: jen csv a numpy, z ostatních souborů nic nepřebírá.
uv run python kod/druhy.py  ->  data/druhy.csv (1. kolo, celý výběr), data/druhy_celek.csv (celý pavouk, 500 turnajů)
"""
import csv
import datetime as dtm
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "data"
PORADI = "ER Q1 Q2 Q3 Q4 Q5 R128 R64 R32 RR R16 QF SF BR F".split()
VYRAZOVACI = "R128 R64 R32 R16 QF SF F".split()


def cislo(s):
    try:
        return int(float(s))
    except ValueError:
        return None


def nacti():
    zapasy = []
    for f in sorted((DATA / "surova").glob("*_matches*.csv")):
        with f.open(newline="", encoding="utf-8") as h:
            for r in csv.DictReader(h):
                a, b, den = cislo(r["winner_id"]), cislo(r["loser_id"]), r["tourney_date"].split(".")[0]
                if a is None or b is None or not r["tourney_id"] or len(den) != 8:
                    continue
                kolo = r["round"]
                zapasy.append({"den": dtm.date(int(den[:4]), int(den[4:6]), int(den[6:])), "tid": r["tourney_id"], "kolo": kolo,
                               "por": 13 if kolo == "f" else PORADI.index(kolo) if kolo in PORADI else 7.5, "c": cislo(r["match_num"]) or 0, "a": a, "b": b,
                               "na": cislo(r["winner_seed"]), "nb": cislo(r["loser_seed"]), "ea": r["winner_entry"].upper(), "eb": r["loser_entry"].upper(),
                               "wo": "W/O" in r["score"], "sex": "M" if f.name[:3] == "atp" else "W"})
    return zapasy


def pravdepodobnost(ha, hb):
    """Šance hráče s (Elo, zápasy) = ha proti hb."""
    d, la, lb = (ha[0] - hb[0]) / 400, math.log(1 + ha[1]), math.log(1 + hb[1])
    return 1 / (1 + math.exp(-1.48983471 * d - 0.18156394 * (la - lb) - 0.07912583 * d * min(la, lb)))


def matice(h):
    return np.array([[pravdepodobnost(a, b) for b in h] for a in h])


def strom(vitez, kolo, tabulka):
    """Pavouk shora: rozbalí vítěze kola na dvojici podstromů."""
    if kolo < 0:
        return vitez
    souper = tabulka[kolo].get(vitez)
    if souper is None:
        raise ValueError
    return (strom(vitez, kolo - 1, tabulka), strom(souper, kolo - 1, tabulka))


def listy(s):
    return listy(s[0]) + listy(s[1]) if isinstance(s, tuple) else [s]


def vyhry_celkem(P, mista):
    """Očekávané výhry každého hráče; `mista` = losy × místa. Slučuje rozdělení postupujících po dvojicích."""
    R, n = mista.shape
    uzly = [np.eye(n)[mista[:, i]] for i in range(n)]
    celkem = np.zeros((R, n))
    while len(uzly) > 1:
        dal = []
        for x, y in zip(uzly[::2], uzly[1::2]):
            z = x * (y @ P.T) + y * (x @ P.T)
            celkem += z
            dal.append(z)
        uzly = dal
    return celkem


def main():
    zap = nacti()
    zap.sort(key=lambda z: (z["den"], z["tid"], z["por"], z["c"]))
    elo, pocet = defaultdict(lambda: 1500.0), defaultdict(int)
    prvni_den, hlavni = {}, defaultdict(list)
    turnaje, snimek = defaultdict(list), {}
    videno, bez_opakovani = set(), []
    for z in zap:  # tentýž zápas zapsaný ve dvou souborech jen jednou
        otisk = (z["sex"], z["tid"], z["kolo"], z["a"], z["b"])
        if otisk not in videno:
            videno.add(otisk)
            bez_opakovani.append(z)
    zap = bez_opakovani
    i = 0
    while i < len(zap):  # po dnech: nejdřív snímek síly, pak teprve zápasy toho dne
        k = i
        while k < len(zap) and zap[k]["den"] == zap[i]["den"]:
            z = zap[k]
            for p in (z["a"], z["b"]):
                h = (z["sex"], p)
                prvni_den.setdefault(h, z["den"])
                if z["kolo"][:1] != "Q" or z["kolo"] == "QF":
                    if z["kolo"] != "ER":
                        t = (z["sex"], z["tid"])
                        if t not in hlavni[h]:
                            hlavni[h].append(t)
                        snimek.setdefault((t, p), (elo[h], pocet[h]))
            if z["kolo"] in VYRAZOVACI:
                turnaje[z["sex"], z["tid"]].append(z)
            k += 1
        for z in zap[i:k]:
            if z["wo"]:
                continue
            a, b = (z["sex"], z["a"]), (z["sex"], z["b"])
            oc = 1 / (1 + 10 ** ((elo[b] - elo[a]) / 400))
            ka, kb = 250 * (pocet[a] + 5) ** -0.4, 250 * (pocet[b] + 5) ** -0.4
            elo[a], elo[b] = elo[a] + ka * (1 - oc), elo[b] - kb * (1 - oc)
            pocet[a] += 1
            pocet[b] += 1
        i = k
    vysl, uloz_celek = [], []
    for t, zz in turnaje.items():
        n = len(zz) + 1
        kola = VYRAZOVACI[-int(math.log2(n)):] if n in (16, 32, 64, 128) else None
        if not kola or zz[0]["den"] > dtm.date(2021, 4, 30):
            continue
        tab = [{z["a"]: z["b"] for z in zz if z["kolo"] == k} for k in kola]
        if [len(x) for x in tab] != [n >> (q + 1) for q in range(len(kola))] or {z["kolo"] for z in zz} != set(kola):
            continue
        try:
            poradi = listy(strom(next(iter(tab[-1])), len(kola) - 1, tab))
        except ValueError:
            continue
        if len(set(poradi)) != n:
            continue
        info = {}
        for z in zz:
            if z["kolo"] == kola[0]:
                info[z["a"]], info[z["b"]] = (z["na"], z["ea"]), (z["nb"], z["eb"])
        nas = [info[p][0] is not None for p in poradi]
        if any(sum(nas[q:q + 4]) != 1 for q in range(0, n, 4)):
            continue
        dobre = []
        for q, p in enumerate(poradi):
            h = (t[0], p)
            if not nas[q] and info[p][1] not in ("LL", "ALT", "AL", "A") and hlavni[h].index(t) < 10 and prvni_den[h] >= dtm.date(1993 if t[0] == "M" else 1996, 1, 1):
                dobre.append(q)
        if dobre:
            vysl.append((t, poradi, nas, dobre))
    with (DATA / "druhy.csv").open("w") as f:
        f.write("sex,tid,pid,prvni\n")
        for t, poradi, nas, dobre in vysl:
            sila = [snimek[t, p] for p in poradi]
            volna = [q for q in range(len(poradi)) if not nas[q]]
            for q in dobre:
                proti = [pravdepodobnost(sila[q], sila[x]) if x != q else 0 for x in range(len(poradi))]
                jini = sum(proti[x] for x in volna) / (len(volna) - 1)
                prumer = sum(proti[m ^ 1] if nas[m ^ 1] else jini for m in volna) / len(volna)
                f.write(f"{t[0]},{t[1]},{poradi[q]},{proti[q ^ 1] - prumer:.6f}\n")
    random.seed(500)
    gen = np.random.default_rng(500)
    with (DATA / "druhy_celek.csv").open("w") as f:
        f.write("sex,tid,pid,celek\n")
        for t, poradi, nas, dobre in random.sample(vysl, min(500, len(vysl))):
            P, n = matice([snimek[t, p] for p in poradi]), len(poradi)
            volna = np.array([q for q in range(n) if not nas[q]])
            X = np.tile(np.arange(n), (401 if n < 128 else 101, 1))
            for r in range(1, len(X)):
                X[r, volna] = gen.permutation(volna)
            c = vyhry_celkem(P, X)
            for q in dobre:
                f.write(f"{t[0]},{t[1]},{poradi[q]},{c[0, q] - c[1:, q].mean():.6f}\n")
    print("turnajů", len(vysl), "řádků", sum(len(x[3]) for x in vysl))


if __name__ == "__main__":
    main()
