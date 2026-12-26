"""Uloží 20 ukázek: vlevo snímek, vpravo značky obou průchodů. Uvnitř skupin losuje, nevybírá okem."""
import importlib
import json

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from spolecne import DATA, SEED, VYSLEDKY

import pandas as pd

v4 = importlib.import_module("04_vyhodnoceni")
klic = json.loads((DATA / "klic.json").read_text())
Z = {p: v4.nacti(p) for p in "AB"}
vyber = pd.read_csv(VYSLEDKY / "vyber.csv").query("prijato == 1")
poradi = dict(zip(vyber.vrstva, vyber.poradi))
rng = np.random.default_rng(SEED + 6)
BARVY = dict(M="#ff3030", D="#30d030", C="#ffb000", S="#30a0ff")
PX = 600
pismo = ImageFont.truetype("Arial.ttf", 15)  # výchozí písmo Pillow nemá češtinu
cil_dir = VYSLEDKY / "ukazky"
cil_dir.mkdir(exist_ok=True)
[f.unlink() for f in cil_dir.glob("*.png")]


def zasahu(k):
    return sum(v4.kryti(klic[k]["cil"], Z[p][k], "MD")[0] >= .5 for p in "AB")


def obraz(kod):
    if kod[0] == "w":
        a = np.asarray(Image.open(DATA / f"zkusebni/{kod}.png").convert("L"), float)
    else:
        v, q = int(kod[1:3]), int(kod[4])
        c, r = q % 2 * 500, q // 2 * 500
        a = np.asarray(Image.open(DATA / f"stare/{v:02d}_{poradi[v]:02d}.jpg").convert("L").crop((c, r, c + 500, r + 500)), float)
    lo, hi = np.percentile(a, [1, 99])
    a = np.clip((a - lo) / max(hi - lo, 20) * 255, 0, 255).astype("uint8")
    return Image.fromarray(a).resize((PX, PX), Image.Resampling.BICUBIC).convert("RGB")


typ = lambda t, *s: [k for k, v in klic.items() if v["typ"] == t and (not s or v["sirka"] in s)]
skupiny = [
    ("umela_2m_nalezena", "umělá mez 2 m, nalezena v obou průchodech", [k for k in typ("mez", 2) if zasahu(k) == 2], 3),
    ("umela_2m_prehlednuta", "umělá mez 2 m, nenalezena", [k for k in typ("mez", 2) if zasahu(k) == 0], 3),
    ("umela_1m", "umělá mez 1 m", typ("mez", 1), 1),
    ("umela_3m", "umělá mez 3 m", typ("mez", 3), 1),
    ("styk_spravne", "umělý styk polí, správně neoznačen za mez", [k for k in typ("styk") if zasahu(k) == 0], 2),
    ("styk_falesna_mez", "umělý styk polí, chybně označen za mez", [k for k in typ("styk") if zasahu(k) == 2], 2),
    ("dochovana_nalezena", "dochovaná mez podle LPIS, nalezena", [k for k in typ("dochovana") if zasahu(k) == 2], 2),
    ("dochovana_prehlednuta", "dochovaná mez podle LPIS, nenalezena", [k for k in typ("dochovana") if zasahu(k) == 0], 2),
    ("ctverec", "čtvrtina vylosovaného čtverce, 250 × 250 m", [f"c{v:02d}_{q}" for v in poradi for q in range(4)], 4),
]
n = 0
for jm, popis, kl, kolik in skupiny:
    for kod in rng.choice(sorted(kl), kolik, replace=False):
        n += 1
        im = obraz(kod)
        m = PX / (125 if kod[0] == "w" else 250)
        xy = lambda b: [(x * m, PX - y * m) for x, y in b]
        zn = im.copy()
        d = ImageDraw.Draw(zn)
        for p, sirka in (("A", 5), ("B", 2)):
            for t, b in Z[p][kod]:
                d.line(xy(b), fill="white" if p == "B" else BARVY[t], width=sirka)
                if p == "B":
                    for x, y in xy(b):
                        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=BARVY[t], outline="white")
        if kod in klic:
            for x, y in xy(klic[kod]["cil"]):
                x, y = np.clip([x, y], 9, PX - 9)
                for o in (im, zn):
                    ImageDraw.Draw(o).polygon([(x, y - 9), (x + 9, y), (x, y + 9), (x - 9, y)], fill="yellow", outline="black")
        out = Image.new("RGB", (2 * PX + 10, PX + 48), "white")
        out.paste(im, (0, 48))
        out.paste(zn, (PX + 10, 48))
        d = ImageDraw.Draw(out)
        d.text((6, 4), f"{n:02d}  {popis}" + ("; žluté kosočtverce = konce hledaného prvku" if kod in klic else ""), fill="black", font=pismo)
        x = 6
        for t, nazev in dict(M="mez", D="dřevinný pás", C="cesta", S="styk").items():
            d.rectangle([x, 28, x + 14, 40], fill=BARVY[t])
            d.text((x + 19, 25), nazev, fill="black", font=pismo)
            x += 40 + 9 * len(nazev)
        d.text((x, 25), "silná čára = 1. průchod; bílá čára s barevnými body = 2. průchod.  Podklad: historická ortofotomapa © CENIA, CC BY 4.0", fill="black", font=pismo)
        out.save(cil_dir / f"{n:02d}_{jm}.png", optimize=True)
print(n)
