"""Cesta A: plocha přes atlite, 200 m, EPSG:3035, a ukazatele z PLAN.md."""

import functools
from dataclasses import dataclass
from pathlib import Path

import atlite
import geopandas as gpd
import numpy as np
import rasterio
from atlite.gis import shape_availability
from rasterio.features import geometry_mask
from shapely.geometry import box

PRAH = 400 * 8760 * 6
MW_NA_KM2 = 2
RES = 200
DILKU = 1000 // RES  # dílků na stranu kilometru EMODnetu
KM2 = (RES / 1000) ** 2

# config.default.yaml, renewable: offwind-*
DRUHY = {
    "offwind-ac": dict(max_depth=60, min_depth=None, max_shore=30e3, min_shore=None),
    "offwind-dc": dict(max_depth=60, min_depth=None, max_shore=None, min_shore=30e3),
    "offwind-float": dict(max_depth=1000, min_depth=60, max_shore=None, min_shore=None),
}


@dataclass
class Vstupy:
    more: gpd.GeoSeries  # jedna země na položku, EPSG:4326
    breh: gpd.GeoDataFrame
    gebco: Path
    natura: Path
    lode: Path | None  # None = první část, lodní vrstva se neotevře


def omezeni(v: Vstupy, druh: str, lode: bool) -> atlite.ExclusionContainer:
    """Stejné volání a pořadí jako determine_availability_matrix.py."""
    p = DRUHY[druh]
    e = atlite.ExclusionContainer(crs=3035, res=RES)
    e.add_raster(v.natura, nodata=0, allow_no_overlap=True)
    if lode:
        pridej_lode(e, v)
    e.add_raster(
        v.gebco,
        codes=functools.partial(np.greater, -p["max_depth"]),
        crs=4326,
        nodata=-1000,
    )
    if p["min_depth"]:
        e.add_raster(
            v.gebco,
            codes=functools.partial(np.greater, -p["min_depth"]),
            crs=4326,
            nodata=-1000,
            invert=True,
        )
    if p["min_shore"] is not None:
        e.add_geometry(v.breh, buffer=p["min_shore"])
    if p["max_shore"] is not None:
        e.add_geometry(v.breh, buffer=p["max_shore"], invert=True)
    return e


def pridej_lode(e, v, mez=PRAH, nodata=255):
    if v.lode is None:
        raise RuntimeError("Lodní vrstva není v této části povolená.")
    e.add_raster(
        v.lode,
        codes=functools.partial(np.less, mez),
        crs=4326,
        nodata=nodata,
        allow_no_overlap=True,
    )


def _po_km(maska, transform, okno):
    """Počty dílků v kilometrových čtvercích; okno = (x0, y1, sloupců, řádků) v km."""
    x0, y1, sl, ra = okno
    cele = np.zeros((ra * DILKU, sl * DILKU), dtype=bool)
    r = round((y1 * 1000 - transform.f) / RES)
    s = round((transform.c - x0 * 1000) / RES)
    h, w = maska.shape
    cele[r : r + h, s : s + w] = maska
    return cele.reshape(ra, DILKU, sl, DILKU).sum(axis=(1, 3)).astype(np.uint8)


def bunky(v: Vstupy, zeme: str, lode: bool, lem: bool = True) -> dict:
    """Plochy země po kilometrových čtvercích EMODnetu.

    w, a a n mají tvar (druh, čtverec) a jsou v km²; x, y je levý dolní roh v km.
    a = vyloučeno lodní vrstvou, n = lodní mapa je tu nenulová (pro kontrolu).

    atlite nahrazuje čtverečky rastrů se středem za hranicí moře hodnotou nodata,
    takže podél pobřeží a hranic vzniká lem s jinou dostupností. lem=True ho
    ponechá jako model, lem=False ho odstraní (pro srovnání s cestou B).
    """
    tvar = v.more.loc[[zeme]].to_crs(3035)
    x0, y0, x1, y1 = tvar.total_bounds
    x0, y0 = int(x0 // 1000) - 4, int(y0 // 1000) - 4
    x1, y1 = int(x1 // 1000) + 5, int(y1 // 1000) + 5
    okno = (x0, y1, x1 - x0, y1 - y0)

    pocitany = tvar if lem else tvar.buffer(3000)

    def plocha(e):
        m, t = shape_availability(pocitany, e)
        if not lem:
            m = m & ~geometry_mask(tvar, m.shape, t)
        return m.astype(bool), t

    prazdne = atlite.ExclusionContainer(crs=3035, res=RES)
    m, t = plocha(prazdne)
    vrstvy = {"more": [_po_km(m, t, okno)], "w": [], "a": [], "n": []}
    if lode:
        nenulove = atlite.ExclusionContainer(crs=3035, res=RES)
        pridej_lode(nenulove, v, mez=0, nodata=0)
        nula, _ = plocha(nenulove)
    for druh in DRUHY:
        bez, t = plocha(omezeni(v, druh, lode=False))
        vrstvy["w"].append(_po_km(bez, t, okno))
        if lode:
            s_lodemi, _ = plocha(omezeni(v, druh, lode=True))
            vrstvy["a"].append(_po_km(bez & ~s_lodemi, t, okno))
            vrstvy["n"].append(_po_km(bez & ~nula, t, okno))
    r, s = np.nonzero(vrstvy["more"][0])
    out = {k: np.stack([p[r, s] for p in ps]) * KM2 for k, ps in vrstvy.items() if ps}
    out["more"] = out["more"][0]
    return out | {"x": x0 + s, "y": y1 - 1 - r}


def po_oblastech(v: Vstupy, zeme: str, strana=50e3) -> tuple[float, float]:
    """Citlivost 6: (W, A) v km² při výpočtu po čtvercových oblastech."""
    tvar = v.more.loc[[zeme]].to_crs(3035).iloc[0]
    x0, y0, x1, y1 = (int(b // strana) for b in tvar.bounds)
    omez = [[omezeni(v, d, lode=s) for s in (False, True)] for d in DRUHY]
    w = a = 0
    for i in range(x0, x1 + 1):
        for j in range(y0, y1 + 1):
            kus = tvar.intersection(
                box(i * strana, j * strana, (i + 1) * strana, (j + 1) * strana)
            )
            if kus.area < 10:  # stejná mez jako base_network.py
                continue
            g = gpd.GeoSeries([kus], crs=3035)
            for bez, s_lod in omez:
                p, q = (shape_availability(g, e)[0].sum(dtype=int) for e in (bez, s_lod))
                w += p
                a += p - q
    return w * KM2, a * KM2


def rusnost(cesty, x, y) -> np.ndarray:
    """Průměr ročních map EMODnetu v čtvercích (x, y km); NaN = mimo pokrytí."""
    vrstvy = []
    for c in cesty:
        with rasterio.open(c) as f:
            t = f.transform
            if f.crs.to_epsg() != 3035 or (t.a, t.e) != (1000, -1000):
                raise ValueError(f"{c}: jiná mřížka než EPSG:3035 po 1 km")
            if t.c % 1000 or t.f % 1000:
                raise ValueError(f"{c}: počátek není násobek 1 000 m")
            s = x - int(t.c // 1000)
            r = int(t.f // 1000) - 1 - y
            uvnitr = (s >= 0) & (s < f.width) & (r >= 0) & (r < f.height)
            data = f.read(1, masked=True)
            h = np.full(len(x), np.nan)
            vyber = data[r[uvnitr], s[uvnitr]]
            h[uvnitr] = np.where(np.ma.getmaskarray(vyber), np.nan, vyber.data)
            vrstvy.append(h)
    vrstvy = np.stack(vrstvy)
    platnych = np.isfinite(vrstvy).sum(axis=0)
    soucet = np.nansum(vrstvy, axis=0)
    return np.where(platnych > 0, soucet / np.maximum(platnych, 1), np.nan)


def nejrusnejsi(w, r, plocha) -> np.ndarray:
    """Podíl každého čtverce vybraný tak, aby součet w dal žádanou plochu.

    Bere se od nejvyššího r; čtverce se stejným r na hranici dostanou stejný díl.
    """
    if plocha > w.sum() * (1 + 1e-9):
        raise ValueError("Žádaná plocha je větší než celek.")
    hodnoty, kde = np.unique(-r, return_inverse=True)
    skupiny = np.bincount(kde, weights=w, minlength=len(hodnoty))
    pred = np.cumsum(skupiny) - skupiny
    dil = np.divide(
        plocha - pred, skupiny, out=np.zeros_like(skupiny), where=skupiny > 0
    )
    return np.clip(dil, 0, 1)[kde]


def shoda(w, a, r) -> dict:
    """S, náhoda, K a nejvyšší dosažitelné K v jedné zemi."""
    W, A = w.sum(), a.sum()
    if A == 0 or A >= W:
        return dict(S=None, nahoda=A / W if W else None, K=None, K_strop=None)
    n = A / W
    S = (nejrusnejsi(w, r, A) * a).sum() / A
    podil = np.divide(a, w, out=np.zeros(len(w)), where=w > 0)
    nej = (nejrusnejsi(w, podil, A) * a).sum() / A
    return dict(S=S, nahoda=n, K=(S - n) / (1 - n), K_strop=(nej - n) / (1 - n))


def rozliseni(w, a, n, r, prah) -> dict:
    """Hlavní číslo H − F a přínos čísel v jedné zemi při pevném prahu rušnosti.

    V kontrole dostane každý nenulový čtvereček stejný díl vyloučení, součet je A.
    """
    rusne = r >= prah
    W1, W0 = w[rusne].sum(), w[~rusne].sum()
    A1, A0 = a[rusne].sum(), a[~rusne].sum()
    out = dict(
        rusne_proc_W=100 * W1 / (W1 + W0),
        klidne_vyloucene_km2=A0,
        rusne_propustene_km2=W1 - A1,
        H=A1 / W1 if W1 else None,
        F=A0 / W0 if W0 else None,
        HF=None,
        HF_kontrola=None,
        prinos=None,
    )
    if W1 and W0:
        dil = (A1 + A0) / n.sum() if A1 + A0 else 0
        out["HF"] = A1 / W1 - A0 / W0
        out["HF_kontrola"] = dil * (n[rusne].sum() / W1 - n[~rusne].sum() / W0)
        out["prinos"] = out["HF"] - out["HF_kontrola"]
    return out


def porovnani(zeme: dict[str, dict]) -> dict:
    """Popisná čísla D, L, S, K. Položky mají 1D pole w, a, r (r bez NaN).

    D0 je D mapy, která v obou zemích vyloučí stejné procento W.
    """
    w = np.concatenate([b["w"] for b in zeme.values()])
    r = np.concatenate([b["r"] for b in zeme.values()])
    A = sum(b["a"].sum() for b in zeme.values())
    dil = nejrusnejsi(w, r, A)
    out, od = {}, 0
    for z, b in zeme.items():
        f = dil[od : od + len(b["w"])]
        od += len(b["w"])
        E = (f * b["w"]).sum()
        D0 = A / w.sum() * b["w"].sum() - E
        out[z] = _radek(b, E) | shoda(b["w"], b["a"], b["r"])
        out[z] |= dict(D0_km2=D0, D0_proc_W=100 * D0 / b["w"].sum())
    return out


def _radek(b, E):
    W, A = b["w"].sum(), b["a"].sum()
    return dict(
        W_km2=W,
        A_km2=A,
        E_km2=E,
        D_km2=A - E,
        D_GW=(A - E) * MW_NA_KM2 / 1000,
        D_proc_W=100 * (A - E) / W,
        L_proc=100 * A / W,
        A_GW=A * MW_NA_KM2 / 1000,
    )
