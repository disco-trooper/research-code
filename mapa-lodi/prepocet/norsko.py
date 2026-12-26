# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy", "rasterio", "geopandas", "pyproj", "shapely", "netCDF4"]
# ///
"""Proč bodový přepočet 25 zemí dává Norsku o 19 132 km² víc: okraj výřezu modelu.

Spuštění: nice -n 15 uv run norsko.py <data> <tmp>   (stejné argumenty jako prepocet.py)

Porovná dva ořezy moře rámem výřezu:
- rovnoběžka: rám ve stupních je rovnoběžka a poledník (tak ořezává model);
- tětiva: zóna se protne obdélníkem bez zahuštění bodů a teprve pak se převede do
  EPSG:3035, kde se okraj stane úsečkou mezi dvěma vzdálenými body.
"""

import json

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.features import geometry_mask
from shapely.geometry import box

import prepocet as p

FRAME = (-12.15, 32.85, 40.95, 72.15)  # skutečný rám mapy počasí modelu
THRESHOLDS = (0.25, 1.0, 3.0, 10.0)
CODES = (
    "AL BA BE BG DE DK EE ES FI FR GB GR HR IE IT LT LV ME NL NO PL PT RO SE SI"
).split()
ISO3 = dict(zip(CODES, (
    "ALB BIH BEL BGR DEU DNK EST ESP FIN FRA GBR GRC HRV IRL ITA LTU LVA MNE NLD "
    "NOR POL PRT ROU SWE SVN").split()))


def clipped(own, dense):
    """Moře země oříznuté rámem, EPSG:3035. dense=True drží rovnoběžku a poledník."""
    frame = box(*FRAME)
    if dense:
        frame = frame.segmentize(0.05)
    return own.intersection(frame).set_crs(4326).to_crs(3035).union_all()


def sliver(geom, sea_ll):
    """Součty na 200m mřížce (bez lemu) uvnitř úzkého tvaru v EPSG:3035."""
    xmin, ymin, xmax, ymax = geom.bounds
    xmin, ymin = np.floor(xmin / 200) * 200, np.floor(ymin / 200) * 200
    ncol, nrow = int(np.ceil((xmax - xmin) / 200)), int(np.ceil((ymax - ymin) / 200))
    t = rasterio.Affine(200, 0, xmin, 0, -200, ymin + nrow * 200)
    rows, cols = np.nonzero(geometry_mask([geom], (nrow, ncol), t, invert=True))
    x = xmin + (cols + 0.5) * 200
    y = ymin + (nrow - rows - 0.5) * 200
    lon, lat = Transformer.from_crs(3035, 4326, always_xy=True).transform(x, y)

    bounds = (lon.min(), lat.min(), lon.max(), lat.max())
    ship = p.read_window(p.TMP / "shipdensity_global.tif", bounds)[0].take(lon, lat, 0)
    depth = p.read_gebco(bounds).take(lon, lat, np.float32(np.nan))
    assert np.isfinite(depth).all()
    natura = p.read_window(p.DATA / "natura.tiff", geom.bounds)[0].take(x, y, 0) != 0
    em = []
    for year in p.YEARS:
        r, nodata = p.read_window(p.TMP / f"emod/vesseldensity_all_{year}.tif", geom.bounds)
        v = r.take(x, y, np.float32(nodata))
        em.append(np.where(v == nodata, np.nan, v))
    em = np.stack(em)
    n = np.isfinite(em).sum(0)
    traffic = np.nansum(em, 0) / np.maximum(n, 1)

    w = ~natura & (depth >= -1000)
    ex = ship > p.SHIP_LIMIT
    km2 = lambda m: float(np.count_nonzero(m)) * p.CELL_KM2
    out = {
        "more": km2(np.ones_like(w)), "W": km2(w), "A": km2(w & ex),
        "natura": km2(natura), "hlubsi_1000": km2(depth < -1000),
        "mimo_emodnet": km2(w & (n == 0)), "nz": km2(w & (ship > 0) & (n > 0)),
        "lat_min": float(lat.min()), "lat_max": float(lat.max()),
        "lon_min": float(lon.min()), "lon_max": float(lon.max()),
    }
    for h in THRESHOLDS:
        b, c = (n > 0) & (traffic >= h), (n > 0) & (traffic < h)
        out[f"{h:g}"] = {
            "B": km2(w & b), "BA": km2(w & b & ex), "C": km2(w & c), "CA": km2(w & c & ex),
            "nzB": km2(w & (ship > 0) & b), "nzC": km2(w & (ship > 0) & c),
        }
    pasy = []
    for a in np.arange(np.floor(lon.min() / 4) * 4, lon.max(), 4):
        m = w & (lon >= a) & (lon < a + 4)
        if m.any():
            pasy.append((float(max(a, lon[m].min())), float(min(a + 4, lon[m].max())), km2(m),
                         float(lat[m].max()), float(np.median(-depth[m]))))
    out["pasy"] = pasy
    return out


def main():
    eez = p.offshore()
    own = {c: eez[eez.ISO_TER1 == ISO3[c]].geometry for c in CODES}
    res = {"ramec": {}}
    for c in CODES:
        sea = own[c].union_all()
        x0, y0, x1, y1 = sea.bounds
        sides = [s for s, hit in zip("ZJVS", (x0 < FRAME[0], y0 < FRAME[1], x1 > FRAME[2], y1 > FRAME[3])) if hit]
        if not sides:
            continue
        par, chord = clipped(own[c], True), clipped(own[c], False)
        plus, minus = chord.difference(par), par.difference(chord)
        row = {"strany": "".join(sides), "navic_more": plus.area / 1e6, "chybi_more": minus.area / 1e6}
        for name, g in (("navic", plus), ("chybi", minus)):
            if g.area > 1e6:
                row[name] = sliver(g, sea)
        res["ramec"][c] = row
        print(c, row["strany"], round(row["navic_more"], 1), round(row["chybi_more"], 1),
              {k: (round(row[k]["W"], 1), round(row[k]["A"], 1)) for k in ("navic", "chybi") if k in row}, flush=True)

    # celé Norsko na mřížce 200 m s rovnoběžkou, stejný program jako hlavní přepočet
    p.CUTOUT = FRAME
    acc, _ = p.country("NOR", eez, p.shores(eez).buffer(30000).values)
    res["NO"] = {k: v * p.CELL_KM2 for k, v in acc.items()}

    # Jan Mayen a Špicberky: jiný ISO_TER1, do modelu nepatří
    full = p.gpd.read_file(p.TMP / "eez/eez_v12_lowres.gpkg")
    res["sjm"] = []
    for r in full[full.ISO_TER1 == "SJM"].itertuples():
        g = r.geometry.intersection(box(*FRAME).segmentize(0.05))
        if not g.is_empty:
            part = p.gpd.GeoSeries([g], crs=4326).to_crs(3035).union_all()
            s = sliver(part, g)
            res["sjm"].append((r.GEONAME, r.POL_TYPE, s["more"], s["W"], s["A"]))
    res["no_max_lat"] = own["NO"].total_bounds[3]
    (p.TMP / "norsko.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


main()
