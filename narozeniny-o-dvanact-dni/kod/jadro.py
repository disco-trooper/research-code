"""Výpočet hlavního testu (PLAN.md). Data dostává zvenku, sám nic nečte."""
from collections import Counter
from math import sqrt
from datumy import Datum, na_novy, posun, rozdil, skupina

HRANICE = 0.05


def wilson(x: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    p, d = x / n, 1 + z * z / n
    s, h = (p + z * z / 2 / n) / d, z * sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d
    return s - h, s + h


def falesne_posuny(stare: Datum) -> set[int]:
    """Kolik dnů smí datum GND předcházet nové datum, aby šlo o falešný test F1."""
    spravny = posun(stare)
    return ({*range(8, 17)} - {spravny}) | {-spravny}


def spocti(osoby: list[tuple[dict, Datum]]) -> dict:
    """osoby: (záznam GND z datumy.gnd_zaznam, staré datum z BBLD)."""
    skupiny, tridy, falesne, pocet_posunu = Counter(), Counter(), 0, 0
    for zaznam, stare in osoby:
        s = skupina(zaznam)
        skupiny[s] += 1
        if s != "tiché":
            continue
        d, nove = zaznam["data"][0], na_novy(stare)
        tridy["staré" if d == stare else "nové" if d == nove else "jiné"] += 1
        fp = falesne_posuny(stare)
        falesne += rozdil(nove, d) in fp
        pocet_posunu += len(fp)
    n = tridy.total()
    if not n:
        return {"skupiny": dict(skupiny), "n": 0}
    lo, hi = wilson(tridy["staré"], n)
    return {"skupiny": dict(skupiny), "n": n, "tridy": dict(tridy), "H": tridy["staré"] / n, "interval": (lo, hi),
            "falesny_posun_prumer": falesne / pocet_posunu,
            "zaver": "hodně" if lo > HRANICE else "málo" if hi < HRANICE else "nerozhodnuto"}
