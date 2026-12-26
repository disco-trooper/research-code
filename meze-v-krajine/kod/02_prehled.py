"""Zmenšeniny kandidátů (2 m/pixel) pro posouzení podílu zemědělské půdy. Argumenty: vrstva:pořadí …"""
import sys

import pandas as pd
from PIL import Image, ImageDraw

from spolecne import DATA, VYSLEDKY, stary

los = pd.read_csv(VYSLEDKY / "losovani.csv").set_index(["vrstva", "poradi"])
chci = [tuple(map(int, a.split(":"))) for a in sys.argv[2:]]
W = 6
list_ = Image.new("L", (W * 260, -(-len(chci) // W) * 275), 255)
for i, (v, p) in enumerate(chci):
    r = los.loc[(v, p)]
    im = stary(r.x0, r.y0, r.x0 + 500, r.y0 + 500, 1000, DATA / f"stare/{v:02d}_{p:02d}.jpg")
    x, y = i % W * 260, i // W * 275
    list_.paste(im.resize((250, 250), Image.Resampling.BOX), (x, y + 14))
    ImageDraw.Draw(list_).text((x, y), f"{v}:{p}", fill=0)
list_.save(sys.argv[1])
