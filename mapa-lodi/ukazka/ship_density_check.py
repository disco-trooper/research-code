# /// script
# requires-python = ">=3.11"
# dependencies = ["geopandas", "h5py", "numpy", "pyproj", "rasterio", "shapely"]
# ///
"""Check the ship density raster behind PyPSA-Eur's `ship_threshold`.

Usage: uv run ship_density_check.py FOLDER

FOLDER must hold the four files listed in README.md, exactly as PyPSA-Eur
downloads them. The script answers two questions for Danish waters:
1. Do the values above the threshold look like counts or like running numbers?
2. How much of the area open to offshore wind does the threshold remove?
"""

import sys
from pathlib import Path

import geopandas as gpd
import h5py
import numpy as np
import pyproj
import rasterio
import shapely
from rasterio.windows import from_bounds

THRESHOLD = 400 * 8760 * 6  # scripts/determine_availability_matrix.py
MAX_DEPTH = 1000  # offwind-float; the three offwind types together cover 0-1000 m

folder = Path(sys.argv[1]).resolve()


def sample(path, x, y):
    """Raster values at points, nearest cell; 0 outside the raster."""
    with rasterio.open(path) as src:
        col = np.floor((x - src.transform.c) / src.transform.a).astype(int)
        row = np.floor((y - src.transform.f) / src.transform.e).astype(int)
        window = ((row.min(), row.max() + 1), (col.min(), col.max() + 1))
        data = src.read(1, window=window, boundless=True, fill_value=0)
        return data[row - row.min(), col - col.min()]


# --- Danish waters, as in scripts/build_offshore_shapes.py
eez = gpd.read_file(
    f"/vsizip/{folder}/World_EEZ_v12_20231025_LR.zip"
    "/World_EEZ_v12_20231025_LR/eez_v12_lowres.gpkg"
)
kinds = ["200NM", "Overlapping claim"]
sea = eez[(eez.ISO_TER1 == "DNK") & eez.POL_TYPE.isin(kinds)].union_all()

# --- ship raster, read straight from the zip (unpacked it needs 13 GB)
with rasterio.open(f"/vsizip/{folder}/shipdensity_global.zip/shipdensity_global.tif") as src:
    window = from_bounds(*sea.bounds, src.transform).round_offsets().round_lengths()
    ships = src.read(1, window=window).astype(np.int64)
    t = src.window_transform(window)
lon = t.c + (np.arange(ships.shape[1]) + 0.5) * t.a
lat = t.f + (np.arange(ships.shape[0]) + 0.5) * t.e
lon, lat = np.meshgrid(lon, lat)
shapely.prepare(sea)
in_sea = shapely.contains_xy(sea, lon, lat)
above = in_sea & (ships > THRESHOLD)

# --- 1. running numbers
print(f"Threshold: {THRESHOLD:,}")
print(f"Danish cells above it: {above.sum():,} of {in_sea.sum():,}\n")

pair = above[:, 1:] & above[:, :-1] & (np.diff(ships, axis=1) == 1)
best, where, run = 0, (0, 0), np.zeros(len(ships), dtype=int)
for c in range(pair.shape[1]):  # longest stretch of neighbours that differ by exactly 1
    run = np.where(pair[:, c], run + 1, 0)
    if run.max() > best:
        best, where = run.max(), (run.argmax(), c + 1)
r, last = where
print(f"Longest west-east run of neighbouring cells rising by exactly 1: {best + 1} cells,")
print(f"at {lat[r, last]:.3f} N, {lon[r, last - best]:.3f} to {lon[r, last]:.3f} E. First ten:")
print("  " + ", ".join(str(v) for v in ships[r, last - best : last + 1][:10]))


def near_number(cells_rows, other_rows):
    """Share of cells with a value within 10 + distance among cells up to 10 columns away."""
    hits = total = 0
    for a, b in zip(cells_rows, other_rows):
        ca, cb = np.flatnonzero(above[a]), np.flatnonzero(above[b])
        gap = np.abs(ca[:, None] - cb[None, :])
        close = (gap > 0) & (gap <= 10)
        diff = np.abs(ships[a, ca][:, None] - ships[b, cb][None, :])
        hits += (close & (diff <= gap + 10)).any(axis=1).sum()
        total += len(ca)
    return 100 * hits / total


rows = np.arange(len(ships))
print(f"\nCells with an almost equal value nearby in the same row: {near_number(rows, rows):.1f} %")
print(f"Same test against a row 50 rows away (control): {near_number(rows, np.roll(rows, 50)):.2f} %")

# --- 2. area removed for offshore wind
lon, lat, above = lon[in_sea], lat[in_sea], above[in_sea]
with h5py.File(folder / "GEBCO_2014_2D.nc") as f:
    glat, glon = f["lat"][:], f["lon"][:]
    i = np.rint((lat - glat[0]) / (glat[1] - glat[0])).astype(int)
    j = np.rint((lon - glon[0]) / (glon[1] - glon[0])).astype(int)
    depth = f["elevation"][i.min() : i.max() + 1, j.min() : j.max() + 1]
    depth = depth[i - i.min(), j - j.min()]
x, y = pyproj.Transformer.from_crs(4326, 3035, always_xy=True).transform(lon, lat)
open_area = (depth >= -MAX_DEPTH) & (sample(folder / "natura.tiff", x, y) == 0)
km2 = (0.005 * 111.32) ** 2 * np.cos(np.radians(lat))  # sphere, good to about 1 %
total, removed = km2[open_area].sum(), km2[open_area & above].sum()
print(f"\nOpen to offshore wind without the ship layer: {total:,.0f} km2")
print(f"Removed by the ship layer: {removed:,.0f} km2 = {100 * removed / total:.1f} %")
