"""Cesta B: táž plocha bez atlite a bez převzorkování.

Body leží po 0,005° jako čtverečky lodní mapy. Hodnoty ostatních vrstev se
čtou přímým výpočtem indexu, plocha dílku je plocha na elipsoidu WGS 84.
S cestou A má společné jen vstupní soubory a tvar moře a břehu. Podmínky
modelu jsou tu schválně napsané znovu.
"""

import numpy as np
import pyproj
import rasterio
import shapely
import xarray as xr
from rasterio.windows import Window

KROK = 0.005


def plocha_dilku(sirka, krok=KROK):
    """Plocha dílku krok × krok stupňů se středem v dané šířce, km²."""
    a, f = 6378.137, 1 / 298.257223563
    e = np.sqrt(f * (2 - f))

    def q(st):
        s = np.sin(np.radians(st))
        return s / (1 - (e * s) ** 2) + np.arctanh(e * s) / e

    pas = q(sirka + krok / 2) - q(sirka - krok / 2)
    return a**2 * (1 - e**2) / 2 * pas * np.radians(krok)


def _vzdalenost(breh, x, y):
    """Vzdálenost od břehu v metrech; uvnitř pevniny nula."""
    kusy = []
    for cara in shapely.get_parts(shapely.boundary(shapely.get_parts(breh))):
        b = shapely.get_coordinates(cara)
        kusy += [b[i : i + 51] for i in range(0, len(b) - 1, 50)]
    strom = shapely.STRtree([shapely.linestrings(k) for k in kusy])
    body = shapely.points(x, y)
    (kde, _), d = strom.query_nearest(body, return_distance=True, all_matches=False)
    out = np.empty(len(x))
    out[kde] = d
    shapely.prepare(breh)
    out[shapely.contains_xy(breh, x, y)] = 0
    return out


def body(more, breh, gebco, natura, lode=None, krok=KROK) -> dict:
    """Body jedné země po `krok` stupních. more, breh: tvary v EPSG:4326 a EPSG:3035."""
    z, j, v, s = more.bounds
    sl = np.arange(np.floor((z + 180) / krok), np.ceil((v + 180) / krok))
    ra = np.arange(np.floor((j + 90) / krok), np.ceil((s + 90) / krok))
    lon, lat = np.meshgrid((sl + 0.5) * krok - 180, (ra + 0.5) * krok - 90)
    shapely.prepare(more)
    v_mori = shapely.contains_xy(more, lon, lat)
    lon, lat = lon[v_mori], lat[v_mori]
    x, y = pyproj.Transformer.from_crs(4326, 3035, always_xy=True).transform(lon, lat)

    with xr.open_dataset(gebco) as ds:
        lat0, lon0 = float(ds.lat[0]), float(ds.lon[0])
        dlat = float(ds.lat[-1] - ds.lat[0]) / (ds.sizes["lat"] - 1)
        dlon = float(ds.lon[-1] - ds.lon[0]) / (ds.sizes["lon"] - 1)
        i = np.rint((lat - lat0) / dlat).astype(int)
        k = np.rint((lon - lon0) / dlon).astype(int)
        i0, k0 = i.min(), k.min()
        vyska = ds.elevation.isel(
            lat=slice(i0, i.max() + 1), lon=slice(k0, k.max() + 1)
        ).values[i - i0, k - k0]

    chranene = _hodnoty(natura, x, y, mimo=0) != 0
    d = _vzdalenost(breh, x, y)
    melke = vyska >= -60
    plovouci = (vyska < -60) & (vyska >= -1000)
    volne = ~chranene
    out = {
        "x": x,
        "y": y,
        "km2": plocha_dilku(lat, krok),
        "pevnina": vyska > 0,  # nad hladinou podle GEBCO, model ji nevyřazuje
        "w": np.stack(
            [volne & melke & (d <= 30e3), volne & melke & (d > 30e3), volne & plovouci]
        ),
    }
    if lode is not None:
        hlaseni = _hodnoty(lode, lon, lat, mimo=0)
        out["nad"] = hlaseni > 400 * 8760 * 6
        out["nenula"] = hlaseni > 0
    return out


def _hodnoty(cesta, x, y, mimo):
    """Hodnoty rastru v bodech podle indexu; mimo rastr a místo nodata je `mimo`."""
    with rasterio.open(cesta) as f:
        t = f.transform
        s = np.floor((x - t.c) / t.a).astype(int)
        r = np.floor((y - t.f) / t.e).astype(int)
        uvnitr = (s >= 0) & (s < f.width) & (r >= 0) & (r < f.height)
        s, r = s[uvnitr], r[uvnitr]
        out = np.full(len(x), mimo, dtype=f.dtypes[0])
        if len(s):
            okno = Window(s.min(), r.min(), np.ptp(s) + 1, np.ptp(r) + 1)
            data = f.read(1, window=okno)[r - r.min(), s - s.min()]
            if f.nodata is not None:
                data[data == f.nodata] = mimo
            out[uvnitr] = data
    return out


def rusnost(cesty, x, y):
    """Průměr ročních map EMODnetu v bodech, NaN mimo pokrytí."""
    soucet, pocet = np.zeros(len(x)), np.zeros(len(x))
    for c in cesty:
        with rasterio.open(c) as f:
            nodata = f.nodata
        h = _hodnoty(c, x, y, mimo=nodata).astype(float)
        ok = np.isfinite(h) & (h != nodata)
        soucet[ok] += h[ok]
        pocet[ok] += 1
    with np.errstate(invalid="ignore"):
        return soucet / np.where(pocet, pocet, np.nan)


def rozliseni(b: dict, prah) -> dict:
    """L, H − F a přínos čísel z bodů. Pole km2, w, nad, nenula (bool) a r.

    Kontrola se počítá jinak než v cestě A: jako průměr přes nenulové body.
    """
    v_w = b["w"]
    km2, nad, nenula = b["km2"][v_w], b["nad"][v_w], b["nenula"][v_w]
    rusne = b["r"][v_w] >= prah
    kontrola = np.zeros(len(km2))
    if nad.any():
        kontrola[nenula] = np.average(nad[nenula], weights=km2[nenula])
    out = dict(
        L_proc=100 * np.average(nad, weights=km2),
        rusne_proc_W=100 * np.average(rusne, weights=km2),
        HF=None,
        prinos=None,
    )
    if rusne.any() and not rusne.all():

        def rozdil(co):
            h, f = (np.average(co[m], weights=km2[m]) for m in (rusne, ~rusne))
            return h - f

        out["HF"] = rozdil(nad)
        out["prinos"] = out["HF"] - rozdil(kontrola)
    return out
