"""Moře a břeh stejně jako PyPSA-Eur na commitu d2824381.

Funkce zjednodus, more_zemi a breh_zemi jsou převzaté a zkrácené ze skriptů
_helpers.py, build_offshore_shapes.py, build_nuts3_shapes.py a build_shapes.py.
SPDX-FileCopyrightText: Contributors to PyPSA-Eur <https://github.com/pypsa/pypsa-eur>
SPDX-License-Identifier: MIT
"""

import unicodedata
from itertools import takewhile
from operator import attrgetter

import country_converter
import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import MultiPolygon, box

# countries z config.default.yaml
ZEME_MODELU = (
    "AL AT BA BE BG CH CZ DE DK EE ES FI FR GB GR HR HU IE IT LT LU LV ME MK "
    "NL NO PL PT RO RS SE SI SK XK"
).split()
VYREZ = (-12.0, 33.0, 42.0, 72.0)
ZAHODIT = (
    "ES703 ES704 ES705 ES706 ES707 ES708 ES709 ES630 ES640 FRY10 FRY20 FRY30 "
    "FRY40 FRY50 NO0B1 NO0B2 PT200 PT300"
).split()
VRATIT = (
    "DE80N DEF08 DK014 DK050 GBH34 GBJ34 GBJ43 NL33A NL33C NL342 NL411 NL412 PL428"
).split()


def zjednodus(tvar, minarea, maxdistance=None, filterremote=True):
    if not isinstance(tvar, MultiPolygon):
        return tvar
    casti = sorted(tvar.geoms, key=attrgetter("area"), reverse=True)
    hlavni = casti[0]
    if hlavni.area <= minarea:
        return hlavni
    dosah = np.sqrt(hlavni.area / (2 * np.pi)) if maxdistance is None else maxdistance
    return MultiPolygon(
        [
            p
            for p in takewhile(lambda p: p.area > minarea, casti)
            if not filterremote or hlavni.distance(p) < dosah
        ]
    )


def more_zemi(eez_gpkg) -> gpd.GeoSeries:
    """Moře všech zemí modelu, EPSG:4326, index je dvoupísmenný kód."""
    cc = country_converter.CountryConverter()
    iso3 = cc.convert(ZEME_MODELU, src="ISO2", to="ISO3")
    df = gpd.read_file(eez_gpkg)
    df = df[df.ISO_TER1.isin(iso3) & df.POL_TYPE.isin(["200NM", "Overlapping claim"])]
    kody = cc.pandas_convert(df.ISO_TER1, to="ISO2", src="ISO3")
    tvary = [zjednodus(g, 0.1, filterremote=False) for g in df.geometry]
    return gpd.GeoSeries(tvary, index=pd.Index(kody, name="name"), crs=df.crs)


def orez(more: gpd.GeoSeries, zeme: str) -> gpd.GeoSeries:
    """Moře jedné země ve výřezu modelu."""
    tvar = more.loc[[zeme]].union_all().intersection(box(*VYREZ))
    return gpd.GeoSeries([tvar], index=[zeme], crs=more.crs)


def _bez_hacku(text):
    text = unicodedata.normalize("NFD", text)
    return "".join(c for c in text if c.isascii() and c != "*")


def breh_zemi(nuts3_geojson, more: gpd.GeoSeries) -> gpd.GeoDataFrame:
    """Tvary zemí modelu, od kterých se měří vzdálenost od břehu (EPSG:4326)."""
    r = gpd.read_file(nuts3_geojson)[["NUTS_ID", "CNTR_CODE", "geometry"]]
    r["country"] = r.CNTR_CODE.replace({"EL": "GR", "UK": "GB"})
    r["id"] = (
        r.NUTS_ID.str.replace("EL", "GR").str.replace("UK", "GB").map(_bez_hacku)
    )
    r = r.set_index("id")[["country", "geometry"]].drop(ZAHODIT, errors="ignore")
    r["geometry"] = r.geometry.difference(more.union_all())

    # simplify_europe: zahodí ostrovy pod 500 km² (Dánsko 65 km²) a dál než 200 km
    lae = r.to_crs(3035).dissolve("country").geometry
    jadro = gpd.GeoSeries(
        [
            zjednodus(g, 65e6 if zeme == "DK" else 500e6, maxdistance=200e3)
            for zeme, g in lae.items()
        ],
        crs=3035,
    ).to_crs(4326)
    jadro = pd.concat([jadro, r.loc[r.index.intersection(VRATIT), "geometry"]])
    casti = r.reset_index().explode(index_parts=False)
    casti = casti[casti.intersects(jadro.union_all())]
    casti = casti[casti.country.isin(ZEME_MODELU)]
    return casti.dissolve("country")[["geometry"]].reset_index()
