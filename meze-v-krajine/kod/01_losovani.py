"""Vylosuje 30 vrstev × pořadí náhradníků (500×500 m), vrstvy podle kraje a nadmořské výšky."""
import json

import numpy as np
import pandas as pd
import shapely
from shapely.geometry import shape

from spolecne import DATA, RUIAN, SEED, VYSLEDKY, stahni, teren

X0, Y0, NX, NY, A = -905000, -1228000, 948, 586, 500
N, NAHRADNICI = 30, 12

dem = teren(X0, Y0, X0 + NX * A, Y0 + NY * A, NX, NY, DATA / "dmr500.tif")
vrstvy = json.loads(stahni(RUIAN, {"f": "json"}, DATA / "ruian.json"))["layers"]
vid = next(v["id"] for v in vrstvy if v["name"] == "VyssiUzemneSamospravnyCelek")
kraje = json.loads(stahni(f"{RUIAN}/{vid}/query", dict(
    where="1=1", outFields="nazev,kod", outSR=5514, maxAllowableOffset=30, f="geojson"), DATA / "kraje.json"))
ix, iy = np.meshgrid(np.arange(NX), np.arange(NY))
x0 = X0 + ix.ravel() * A
y0 = Y0 + (NY - 1 - iy.ravel()) * A
kraj = np.full(x0.size, "", dtype=object)
for f in kraje["features"]:
    g = shape(f["geometry"])
    shapely.prepare(g)
    kraj[shapely.contains_xy(g, x0 + A / 2, y0 + A / 2)] = f["properties"]["nazev"]
d = pd.DataFrame(dict(x0=x0, y0=y0, vyska=dem.ravel().round(1), kraj=kraj))
d = d[d.kraj != ""].sort_values(["kraj", "vyska", "x0", "y0"], ignore_index=True)
print("krajů:", d.kraj.nunique(), "čtverců v rámci:", len(d), "≈ km²:", len(d) / 4)
d["vrstva"] = np.arange(len(d)) * N // len(d) + 1
rng = np.random.default_rng(SEED)
los = pd.concat([g.iloc[rng.permutation(len(g))[:NAHRADNICI]].assign(poradi=range(1, NAHRADNICI + 1))
                 for _, g in d.groupby("vrstva")])
VYSLEDKY.mkdir(exist_ok=True)
los[["vrstva", "poradi", "kraj", "vyska", "x0", "y0"]].to_csv(VYSLEDKY / "losovani.csv", index=False)
print(los[los.poradi == 1].to_string(index=False))
