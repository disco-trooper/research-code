"""Listy pro jeden průchod (A/B): vlastní pořadí, otočení a zrcadlení. Souřadnice cíle: metry od JZ rohu."""
import sys

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

from spolecne import DATA, SEED, VYSLEDKY, uloz_json

pruchod = sys.argv[1]
rng = np.random.default_rng([SEED, ord(pruchod)])
vyber = pd.read_csv(VYSLEDKY / "vyber.csv").query("prijato == 1")
pol = [[f"c{v:02d}_{q}"] for v in vyber.vrstva for q in range(4)]
okna = [f"w{k:03d}" for k in range(1, 271)]
okna = [okna[i] for i in rng.permutation(270)]
pol += [okna[i:i + 4] for i in range(0, 270, 4)]
poradi = dict(zip(vyber.vrstva, vyber.poradi))


def nacti(kod):
    if kod[0] == "w":
        return Image.open(DATA / f"zkusebni/{kod}.png")
    v, q = int(kod[1:3]), int(kod[4])
    im = Image.open(DATA / f"stare/{v:02d}_{poradi[v]:02d}.jpg").convert("L")
    c, r = q % 2 * 500, q // 2 * 500
    return im.crop((c, r, c + 500, r + 500))


cil = DATA / f"listy_{pruchod}"
cil.mkdir(exist_ok=True)
manifest = {}
for n, i in enumerate(rng.permutation(len(pol)), 1):
    list_ = Image.new("L", (1030, 1030), 255)
    d = ImageDraw.Draw(list_)
    casti = []
    for j, kod in enumerate(pol[i]):
        a = np.asarray(nacti(kod), float)
        lo, hi = np.percentile(a, [1, 99])
        a = np.clip((a - lo) / max(hi - lo, 20) * 255, 0, 255).astype("uint8")
        rot, zrc = int(rng.integers(4)), bool(rng.integers(2))
        a = np.rot90(a[:, ::-1] if zrc else a, rot)
        s = a.shape[0] * 2
        x, y = (j % 2 * 500, j // 2 * 500)
        list_.paste(Image.fromarray(a).resize((s, s), Image.Resampling.BICUBIC), (30 + x, 30 + y))
        casti.append(dict(kod=kod, x=x, y=y, strana=s, rot=rot, zrc=zrc))
    if len(casti) > 1 or casti[0]["strana"] == 500:
        d.line([(530, 30), (530, 1030)], fill=255, width=3)
        d.line([(30, 530), (1030, 530)], fill=255, width=3)
    for k in range(0, 1000, 50):
        dl = 8 if k % 100 == 0 else 4
        d.line([(30 + k, 30 - dl), (30 + k, 30)], fill=0)
        d.line([(30 - dl, 30 + k), (30, 30 + k)], fill=0)
        if k % 100 == 0:
            d.text((32 + k, 8), str(k), fill=0)
            d.text((2, 32 + k), str(k), fill=0)
    d.text((2, 2), f"{pruchod}{n:03d}", fill=0)
    list_.save(cil / f"{n:03d}.png")
    manifest[f"{n:03d}"] = casti
uloz_json(DATA / f"manifest_{pruchod}.json", manifest)
print("listů:", len(manifest))
