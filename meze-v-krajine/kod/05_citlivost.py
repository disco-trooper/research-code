"""Doplňkové kontroly vymyšlené až po otevření klíče. Verdikty nemění, délky ani hustoty nevypisují."""
import json

import numpy as np
from PIL import Image

import importlib

from spolecne import DATA, VYSLEDKY, uloz_json

v4 = importlib.import_module("04_vyhodnoceni")

klic = json.loads((DATA / "klic.json").read_text())
Z = {p: v4.nacti(p) for p in "AB"}
poloha = {p: {c["kod"]: (c["rot"] % 4, bool(c["zrc"])) for li in json.loads((DATA / f"manifest_{p}.json").read_text()).values() for c in li} for p in "AB"}
stejne = {k for k in poloha["A"] if poloha["A"][k] == poloha["B"][k]}
okno = {k: np.asarray(Image.open(DATA / f"zkusebni/{k}.png").convert("L")) for k in klic}
bez_snimku = {k for k, a in okno.items() if ((a < 4) | (a > 251)).mean() > 0.05}


def podily(kl, dosah=6, tridy="MD"):
    v4.DOSAH = dosah
    r = {}
    for n, f in {"umělé meze 2 m": lambda v: v["typ"] == "mez" and v["sirka"] == 2, "umělé meze všechny": lambda v: v["typ"] == "mez",
                 "dochované": lambda v: v["typ"] == "dochovana", "styky": lambda v: v["typ"] == "styk"}.items():
        k_ = [k for k in kl if f(klic[k])]
        r[n] = dict(n=len(k_), nalezeno=round(100 * np.mean([v4.kryti(klic[k]["cil"], Z[p][k], tridy)[0] >= .5 for k in k_ for p in "AB"]), 1))
    return r


ven = {
    "obrazů se stejnou orientací v obou průchodech": [len(stejne), len(poloha["A"])],
    "zkušebních oken s víc než 5 % krajních hodnot": len(bez_snimku),
    "základ": podily(klic),
    "bez stejné orientace": podily(set(klic) - stejne),
    "bez oken s krajními hodnotami": podily(set(klic) - bez_snimku),
    "dosah 4 m": podily(klic, 4),
    "dosah 10 m": podily(klic, 10),
    "jen třída M": podily(klic, tridy="M"),
    "jakákoli značka": podily(klic, tridy="MDCS"),
}
m2 = [k for k, v in klic.items() if v["typ"] == "mez" and v["sirka"] == 2]
ven["umělé meze 2 m podle |kontrastu| (0–255)"] = {
    n: dict(n=len(kl), nalezeno=round(100 * np.mean([v4.kryti(klic[k]["cil"], Z[p][k], "MD")[0] >= .5 for k in kl for p in "AB"]), 1))
    for n, kl in {"pod 18": [k for k in m2 if abs(klic[k]["kontrast"]) < 18], "18 a víc": [k for k in m2 if abs(klic[k]["kontrast"]) >= 18]}.items()}
uloz_json(VYSLEDKY / "citlivost.json", ven)
print(json.dumps(ven, ensure_ascii=False, indent=1))
