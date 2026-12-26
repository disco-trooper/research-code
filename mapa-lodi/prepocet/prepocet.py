# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy", "rasterio", "geopandas", "pyproj", "shapely", "netCDF4"]
# ///
"""Nezávislý přepočet zkoušky „vadná mapa lodí“ pro Dánsko a Řecko.

Spuštění: nice -n 15 uv run prepocet.py <data> <tmp> [--mista]
<data> = vstupy zkoušky (jen se čtou), <tmp> = adresář, kde leží rozbalené
shipdensity_global.tif, emod/, eez/ a nuts/.

Nastavení podle PyPSA-Eur d2824381 a atlite 0.8.0, ale bez knihovny atlite:
mřížka 200 m v EPSG:3035, hodnoty nejbližším sousedem ze středu čtverečku.
"""

import json
import sys
from pathlib import Path

import geopandas as gpd
import netCDF4
import numpy as np
import rasterio
import shapely
from pyproj import Transformer
from rasterio.features import geometry_mask
from rasterio.windows import Window

DATA, TMP = Path(sys.argv[1]), Path(sys.argv[2])
RES = 200
CELL_KM2 = RES * RES / 1e6
SHIP_LIMIT = 400 * 8760 * 6  # config ship_threshold * 8760 * 6
BUSY = 3.0  # h na km² za měsíc
YEARS = (2017, 2018, 2019, 2020)
# cutout europe: x -12..42, y 33..72, krok 0,3 (buňky sahají o půl kroku dál)
CUTOUT = (-12.15, 32.85, 42.15, 72.15)
CHUNK = 500
TYPES = ("offwind-ac", "offwind-dc", "offwind-float")

MODEL_ISO3 = (
    "ALB AUT BIH BEL BGR CHE CZE DEU DNK EST ESP FIN FRA GBR GRC HRV HUN IRL ITA "
    "LTU LUX LVA MNE MKD NLD NOR POL PRT ROU SRB SWE SVN SVK XKX"
).split()
# kódy zemí v NUTS
MODEL_NUTS = (
    "AL AT BA BE BG CH CZ DE DK EE ES FI FR UK EL HR HU IE IT LT LU LV ME MK NL "
    "NO PL PT RO RS SE SI SK XK"
).split()
DROP_NUTS = (
    "ES703 ES704 ES705 ES706 ES707 ES708 ES709 ES630 ES640 FRY10 FRY20 FRY30 "
    "FRY40 FRY50 NO0B1 NO0B2 PT200 PT300"
).split()
KEEP_NUTS = (
    "DE80N DEF08 DK014 DK050 UKH34 UKJ34 UKJ43 NL33A NL33C NL342 NL411 NL412 PL428"
).split()


# ---------------------------------------------------------------- tvary
def big_parts(geom, minarea, maxdistance=None):
    """Jako _simplify_polys: z multipolygonu zahodí malé (a vzdálené) kusy."""
    if geom.geom_type != "MultiPolygon":
        return geom
    parts = sorted(geom.geoms, key=lambda p: p.area, reverse=True)
    main = parts[0]
    if main.area <= minarea:
        return main
    keep = [p for p in parts if p.area > minarea]
    if maxdistance is not None:
        keep = [p for p in keep if main.distance(p) < maxdistance]
    return shapely.MultiPolygon(keep)


def offshore():
    """Zóny moře všech zemí modelu, po řádcích zjednodušené (EPSG:4326)."""
    eez = gpd.read_file(TMP / "eez/eez_v12_lowres.gpkg")
    eez = eez[eez.ISO_TER1.isin(MODEL_ISO3) & eez.POL_TYPE.isin(["200NM", "Overlapping claim"])]
    eez = eez[["ISO_TER1", "POL_TYPE", "GEONAME", "geometry"]].copy()
    eez["geometry"] = [big_parts(g, 0.1) for g in eez.geometry]
    return eez


def shores(eez):
    """Břehy zemí modelu jako country_shapes (EPSG:3035)."""
    n = gpd.read_file(TMP / "nuts/NUTS_RG_01M_2021_4326_LEVL_3.geojson")
    n = n[n.CNTR_CODE.isin(MODEL_NUTS) & ~n.NUTS_ID.str.replace("EL", "GR").isin(DROP_NUTS)]
    n = n.set_index("NUTS_ID")[["CNTR_CODE", "geometry"]].copy()
    sea = eez.geometry.union_all()
    shapely.prepare(sea)
    n["geometry"] = n.geometry.difference(sea)

    cover = n.to_crs(3035).groupby("CNTR_CODE").geometry.apply(lambda s: s.union_all())
    cover = gpd.GeoSeries(
        [big_parts(g, (65 if c == "DK" else 500) * 1e6, 200e3) for c, g in cover.items()],
        crs=3035,
    ).to_crs(4326)
    shape = shapely.union_all(
        list(cover) + list(n.loc[n.index.isin(KEEP_NUTS), "geometry"])
    )
    shapely.prepare(shape)

    parts = n.explode(index_parts=False)
    parts = parts[shapely.intersects(shape, parts.geometry.values)]
    kept = parts.groupby(level=0).geometry.apply(lambda s: s.union_all())
    kept = gpd.GeoSeries(kept, crs=4326)
    return kept.to_crs(3035)


# ---------------------------------------------------------------- rastry
class Raster:
    """Výřez rastru s indexací nejbližším sousedem."""

    def __init__(self, arr, x0, dx, y0, dy):
        # x0, y0 = vnější hrana prvního pixelu; dx, dy = krok (dy smí být záporné)
        self.arr, self.x0, self.dx, self.y0, self.dy = arr, x0, dx, y0, dy

    def index(self, x, y):
        col = np.floor((x - self.x0) / self.dx).astype(np.int64)
        row = np.floor((y - self.y0) / self.dy).astype(np.int64)
        ok = (row >= 0) & (row < self.arr.shape[0]) & (col >= 0) & (col < self.arr.shape[1])
        return row, col, ok

    def take(self, x, y, fill):
        row, col, ok = self.index(x, y)
        out = np.full(x.shape, fill, self.arr.dtype)
        out[ok] = self.arr[row[ok], col[ok]]
        return out

    def inside(self, geom):
        """Pixely, jejichž střed leží v geometrii (lem atlite)."""
        t = rasterio.Affine(self.dx, 0, self.x0, 0, self.dy, self.y0)
        m = geometry_mask([geom], self.arr.shape, t, invert=True)
        return Raster(m, self.x0, self.dx, self.y0, self.dy)


def read_window(path, bounds):
    with rasterio.open(path) as r:
        t = r.transform
        left, bottom, right, top = bounds
        c0 = max(int((left - t.c) / t.a) - 2, 0)
        c1 = min(int((right - t.c) / t.a) + 3, r.width)
        r0 = max(int((top - t.f) / t.e) - 2, 0)
        r1 = min(int((bottom - t.f) / t.e) + 3, r.height)
        arr = r.read(1, window=Window(c0, r0, c1 - c0, r1 - r0))
        nodata = r.nodata
    return Raster(arr, t.c + c0 * t.a, t.a, t.f + r0 * t.e, t.e), nodata


def read_gebco(bounds):
    with netCDF4.Dataset(DATA / "GEBCO_2014_2D.nc") as d:
        lat, lon = d["lat"][:].data, d["lon"][:].data
        step = (lat[-1] - lat[0]) / (len(lat) - 1)
        xstep = (lon[-1] - lon[0]) / (len(lon) - 1)
        left, bottom, right, top = bounds
        c0 = max(int((left - lon[0]) / xstep) - 2, 0)
        c1 = min(int((right - lon[0]) / xstep) + 3, len(lon))
        r0 = max(int((bottom - lat[0]) / step) - 2, 0)
        r1 = min(int((top - lat[0]) / step) + 3, len(lat))
        d["elevation"].set_auto_mask(False)
        arr = d["elevation"][r0:r1, c0:c1]
    assert np.isfinite(arr).all()
    return Raster(arr, lon[c0] - xstep / 2, xstep, lat[r0] - step / 2, step)


# ---------------------------------------------------------------- výpočet
def country(iso, eez, coast):
    own = eez[eez.ISO_TER1 == iso]
    sea_ll = own.geometry.union_all()
    sea = own.to_crs(3035).geometry.union_all()
    claim = own[own.POL_TYPE == "Overlapping claim"].to_crs(3035).geometry
    xmin, ymin, xmax, ymax = sea.bounds
    xmin, ymin = np.floor(xmin / 1000) * 1000, np.floor(ymin / 1000) * 1000
    xmax, ymax = np.ceil(xmax / 1000) * 1000, np.ceil(ymax / 1000) * 1000
    ncol, nrow = int((xmax - xmin) / RES), int((ymax - ymin) / RES)

    ll_bounds = sea_ll.bounds
    ship, ship_nodata = read_window(TMP / "shipdensity_global.tif", ll_bounds)
    gebco = read_gebco(ll_bounds)
    natura, _ = read_window(DATA / "natura.tiff", sea.bounds)
    ship_in = ship.inside(sea_ll)
    gebco_in = gebco.inside(sea_ll)
    natura_in = natura.inside(sea)
    emod = {}
    for year in YEARS:
        raster, nodata = read_window(TMP / f"emod/vesseldensity_all_{year}.tif", sea.bounds)
        raster.arr = np.where(raster.arr == nodata, np.nan, raster.arr).astype(np.float32)
        assert not (raster.arr < 0).any()
        assert raster.x0 % 1000 == 0 and raster.y0 % 1000 == 0 and raster.dx == 1000
        emod[year] = raster

    to_ll = Transformer.from_crs(3035, 4326, always_xy=True)
    acc: dict[str, float] = {}
    sample = []  # moře bez lodní vrstvy, podmnožina pro losování míst

    def add(key, mask):
        acc[key] = acc.get(key, 0) + int(np.count_nonzero(mask))

    rng = np.random.default_rng(20261225)
    for r0 in range(0, nrow, CHUNK):
        h = min(CHUNK, nrow - r0)
        t = rasterio.Affine(RES, 0, xmin, 0, -RES, ymax - r0 * RES)
        in_sea = geometry_mask([sea], (h, ncol), t, invert=True)
        if not in_sea.any():
            continue
        near = geometry_mask(coast, (h, ncol), t, invert=True)  # do 30 km od břehu
        in_claim = geometry_mask(claim, (h, ncol), t, invert=True) if len(claim) else np.zeros_like(in_sea)
        rows, cols = np.nonzero(in_sea)
        x = xmin + (cols + 0.5) * RES
        y = ymax - (r0 + rows + 0.5) * RES
        near, in_claim = near[rows, cols], in_claim[rows, cols]
        lon, lat = to_ll.transform(x, y)

        add("more", np.ones_like(x, bool))
        cut = (lon >= CUTOUT[0]) & (lat >= CUTOUT[1]) & (lon <= CUTOUT[2]) & (lat <= CUTOUT[3])
        add("mimo_vyrez", ~cut)
        x, y, lon, lat, near, in_claim = (a[cut] for a in (x, y, lon, lat, near, in_claim))

        ship_v = ship.take(lon, lat, 0)
        assert not (ship_v == ship_nodata).any()
        depth = gebco.take(lon, lat, np.float32(np.nan))
        assert np.isfinite(depth).all()
        nat = natura.take(x, y, 0) != 0
        em = np.stack([emod[yr].take(x, y, np.float32(np.nan)) for yr in YEARS])
        valid = np.isfinite(em)
        n_valid = valid.sum(0)
        covered = n_valid > 0
        traffic = np.where(valid, em, 0).sum(0) / np.maximum(n_valid, 1)
        busy = covered & (traffic >= BUSY)
        calm = covered & (traffic < BUSY)

        # varianta "lem" = jako atlite: pixel se středem mimo moře dostane náhradní hodnotu
        variants = {
            "lem": (
                np.where(ship_in.take(lon, lat, False), ship_v, 0),
                np.where(gebco_in.take(lon, lat, False), depth, -1000.0),
                nat & natura_in.take(x, y, False),
            ),
            "cisty": (ship_v, depth, nat),
        }
        # pojetí „jen 0 až 60 m“: GEBCO >= 0 (nebo > 0) se z W vyřadí; model to nedělá
        lem_d = variants["lem"][1]
        variants |= {
            "lem_bez_ge0": (variants["lem"][0], np.where(lem_d >= 0, -2000.0, lem_d), variants["lem"][2]),
            "cisty_bez_ge0": (ship_v, np.where(depth >= 0, -2000.0, depth), nat),
            "cisty_bez_gt0": (ship_v, np.where(depth > 0, -2000.0, depth), nat),
         }
        for name, (s, d, nt) in variants.items():
            shallow = d >= -60.0
            deep = (d < -60.0) & (d >= -1000.0)
            kinds = {
                "offwind-ac": ~nt & shallow & near,
                "offwind-dc": ~nt & shallow & ~near,
                "offwind-float": ~nt & deep,
            }
            ex = s > SHIP_LIMIT
            w_all = kinds["offwind-ac"] | kinds["offwind-dc"] | kinds["offwind-float"]
            for kind, w in [*kinds.items(), ("celkem", w_all)]:
                k = f"{name}|{kind}|"
                add(k + "W", w)
                add(k + "A", w & ex)
                add(k + "Wcov", w & covered)
                add(k + "busy", w & busy)
                add(k + "busyA", w & busy & ex)
                add(k + "calm", w & calm)
                add(k + "calmA", w & calm & ex)
            add(f"{name}|celkem|nenulove", w_all & (s > 0))
            add(f"{name}|celkem|claim", w_all & in_claim)
            add(f"{name}|celkem|claimA", w_all & in_claim & ex)
            add(f"{name}|celkem|sous", w_all & (d >= 0))
            add(f"{name}|celkem|sousA", w_all & (d >= 0) & ex)
            add(f"{name}|celkem|nula", w_all & (d == 0))
            add(f"{name}|celkem|sous_busy", w_all & (d >= 0) & busy)
            add(f"{name}|celkem|sous_busyA", w_all & (d >= 0) & busy & ex)
            add(f"{name}|celkem|sous_near", w_all & (d >= 0) & near)
            if name == "lem":  # jiné prahy a jednotlivé roky, plus kontrola „jen kde byla loď“
                nz = w_all & (s > 0)
                add("v|nz", nz & covered)
                for label, (hours, cov) in {
                    **{f"práh {p}": (traffic, covered) for p in (0.25, 1, 3, 10)},
                    **{f"rok {yr}": (em[i], valid[i]) for i, yr in enumerate(YEARS)},
                }.items():
                    limit = float(label.split()[1]) if label.startswith("práh") else BUSY
                    b = cov & (hours >= limit)
                    c = cov & (hours < limit)
                    add(f"v|{label}|busy", w_all & b)
                    add(f"v|{label}|busyA", w_all & b & ex)
                    add(f"v|{label}|calm", w_all & c)
                    add(f"v|{label}|calmA", w_all & c & ex)
                    add(f"v|{label}|nzbusy", nz & b)
                    add(f"v|{label}|nzcalm", nz & c)

        w = ~nat & (depth >= -1000.0)
        pick = np.flatnonzero(w & (rng.random(x.size) < 1e-3))
        sample.extend(
            (float(lat[i]), float(lon[i]), float(x[i]), float(y[i]), int(ship_v[i]),
             float(traffic[i]) if covered[i] else None, float(depth[i]))
            for i in pick
        )
    return acc, sample


def variants_table(acc):
    """H, F, H−F a H−F v kontrole, kde nenulové čtverečky mají stejný díl A."""
    rows = {}
    for label in sorted({k.split("|")[1] for k in acc if k.count("|") == 2 and k.startswith("v|")}):
        g = lambda key: acc[f"v|{label}|{key}"]
        B, C = g("busy"), g("calm")
        a = g("busyA") + g("calmA")
        share = a / acc["v|nz"]
        hf = g("busyA") / B - g("calmA") / C
        control = share * (g("nzbusy") / B - g("nzcalm") / C)
        rows[label] = {
            "rusne_pct": round(100 * B / (B + C), 3),
            "H_pct": round(100 * g("busyA") / B, 3),
            "F_pct": round(100 * g("calmA") / C, 3),
            "H_F": round(hf, 4),
            "H_F_kontrola": round(control, 4),
            "prinos": round(hf - control, 4),
            "klidne_vyrazene_pct_W": round(100 * g("calmA") / (B + C), 3),
        }
    return rows


def summary(acc, name, kind):
    g = lambda key: acc[f"{name}|{kind}|{key}"] * CELL_KM2
    W, A, Wc, B, BA, C, CA = (g(k) for k in ("W", "A", "Wcov", "busy", "busyA", "calm", "calmA"))
    pct = lambda a, b: round(100 * a / b, 3) if b else None
    return {
        "W_km2": round(W, 1),
        "A_km2": round(A, 1),
        "A_pct": pct(A, W),
        "pokryti_pct": pct(Wc, W),
        "rusne_pct": pct(B, Wc),
        "H_pct": pct(BA, B),
        "F_pct": pct(CA, C),
        "H_F_pb": round(100 * (BA / B - CA / C), 3) if B and C else None,
    }


def main():
    eez = offshore()
    coast = shores(eez).buffer(30000).values
    out, samples = {}, {}
    for iso in ("DNK", "GRC"):
        acc, samples[iso] = country(iso, eez, coast)
        out[iso] = {
            "more_km2": round(acc["more"] * CELL_KM2, 1),
            "mimo_vyrez_km2": round(acc["mimo_vyrez"] * CELL_KM2, 1),
        }
        for name in ("lem", "cisty"):
            out[iso][name] = {kind: summary(acc, name, kind) for kind in (*TYPES, "celkem")}
            g = lambda key: acc[f"{name}|celkem|{key}"]
            out[iso][name]["celkem"] |= {
                "nenulove_pct": round(100 * g("nenulove") / g("W"), 3),
                "claim_pct_W": round(100 * g("claim") / g("W"), 3),
                "A_pct_bez_claim": round(100 * (g("A") - g("claimA")) / (g("W") - g("claim")), 3),
                "sous_pct_W": round(100 * g("sous") / g("W"), 3),
                "A_pct_bez_sous": round(100 * (g("A") - g("sousA")) / (g("W") - g("sous")), 3),
                "sous_km2": round(g("sous") * CELL_KM2, 1),
                "nula_km2": round(g("nula") * CELL_KM2, 1),
                "sous_do_30km_km2": round(g("sous_near") * CELL_KM2, 1),
                "sous_rusne_pct": round(100 * g("sous_busy") / g("sous"), 3),
                "sous_H_pct": round(100 * g("sous_busyA") / g("sous_busy"), 3),
                "sous_F_pct": round(100 * (g("sousA") - g("sous_busyA")) / (g("sous") - g("sous_busy")), 3),
            }
        for name in ("lem_bez_ge0", "cisty_bez_ge0", "cisty_bez_gt0"):
            out[iso][name] = {"celkem": summary(acc, name, "celkem")}
        out[iso]["varianty"] = variants_table(acc)
        print(iso, json.dumps(out[iso], ensure_ascii=False), flush=True)
    (TMP / "vysledek.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))

    # 20 náhodných míst z W: 10 v každé zemi
    rng = np.random.default_rng(12)
    for iso in ("DNK", "GRC"):
        for i in rng.choice(len(samples[iso]), 10, replace=False):
            lat, lon, x, y, ship, traffic, depth = samples[iso][i]
            print(f"MISTO {iso} {lat:.4f} {lon:.4f} x={x:.0f} y={y:.0f} lode={ship} "
                  f"emod={traffic} hloubka={depth:.0f} vyradi={ship > SHIP_LIMIT}")


if __name__ == "__main__":
    main()
