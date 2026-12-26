"""Umělé mapy se známým výsledkem. Spuštění: uv run pytest -q

Každá umělá země je čtverec moře 100 × 100 km (EPSG:3035), pevnina leží na
západ od něj. Od břehu: 60 km mělčina 30 m, 20 km hloubka 200 m, 20 km hloubka
2 000 m. Jižních 10 km je Natura 2000.
Čekané W: ac 30 × 90, dc 30 × 90, plovoucí 20 × 90, celkem 7 200 km².
"""

import hashlib
import json
from dataclasses import replace

import geopandas as gpd
import numpy as np
import pyproj
import pytest
import rasterio
import xarray as xr
from rasterio.transform import from_origin
from rasterio.windows import Window
from shapely.geometry import box

import cesta_a
import cesta_b
import pricina
import zaver
import zkouska

ROHY = {"DK": (4_250_000, 3_600_000), "GR": (5_500_000, 1_500_000)}
KM = 1000
DO_LAEA = pyproj.Transformer.from_crs(4326, 3035, always_xy=True)
Z_LAEA = pyproj.Transformer.from_crs(3035, 4326, always_xy=True)
PRAH = 21_024_000


def _tif(cesta, tvar, typ, transform, crs, kusy, vypln=0, nodata=None):
    """Uloží rastr s výplní a do něj výřezy [(řádek, sloupec, pole)]."""
    with rasterio.open(
        cesta, "w", driver="GTiff", height=tvar[0], width=tvar[1], count=1, dtype=typ,
        crs=crs, transform=transform, nodata=nodata, compress="deflate", tiled=True,
    ) as f:  # fmt: skip
        if vypln:
            f.write(np.full(tvar, vypln, typ), 1)
        for r, sl, d in kusy:
            f.write(d.astype(typ), 1, window=Window(sl, r, d.shape[1], d.shape[0]))
    return cesta


def _stupne(krok, z=7, j=33, v=27, s=59):
    """Mřížka ve stupních: tvar, transform a výřez kolem každé země.

    Výřez je (řádek, sloupec, u, v); u, v jsou km od jihozápadního rohu země."""
    n = round(1 / krok)
    vyrezy = {}
    for zeme, (x0, y0) in ROHY.items():
        b = Z_LAEA.transform_bounds(x0 - 50e3, y0 - 50e3, x0 + 150e3, y0 + 150e3)
        sl = np.arange(round((b[0] - z) * n), round((b[2] - z) * n))
        ra = np.arange(round((s - b[3]) * n), round((s - b[1]) * n))
        lon, lat = np.meshgrid(z + (sl + 0.5) * krok, s - (ra + 0.5) * krok)
        x, y = DO_LAEA.transform(lon, lat)
        vyrezy[zeme] = (ra[0], sl[0], (x - x0) / KM, (y - y0) / KM)
    return ((s - j) * n, (v - z) * n), from_origin(z, s, krok, krok), vyrezy


@pytest.fixture(scope="module")
def svet(tmp_path_factory):
    d = tmp_path_factory.mktemp("svet")
    rohy = ROHY.values()
    more = gpd.GeoSeries(
        [box(x, y, x + 100e3, y + 100e3).segmentize(1000) for x, y in rohy],
        index=list(ROHY),
        crs=3035,
    ).to_crs(4326)
    breh = gpd.GeoDataFrame(
        geometry=[box(x - 50e3, y - 100e3, x, y + 200e3) for x, y in rohy], crs=3035
    )
    tvar, t, vyrezy = _stupne(1 / 120)
    vyska = np.full(tvar, -2000, "f4")
    for r, sl, u, _ in vyrezy.values():
        vyska[r : r + u.shape[0], sl : sl + u.shape[1]] = np.select(
            [u < 0, u < 60, u < 80], [50, -30, -200], -2000
        )
    xr.Dataset(
        {"elevation": (("lat", "lon"), vyska[::-1])},
        {
            "lat": 33 + (np.arange(tvar[0]) + 0.5) / 120,
            "lon": 7 + (np.arange(tvar[1]) + 0.5) / 120,
        },
    ).to_netcdf(d / "gebco.nc")
    natura = [
        ((3_800_000 - y - 10_000) // 100, (x - 4_200_000) // 100, np.ones((200, 1000)))
        for x, y in rohy
    ]  # y − 10 km až y + 10 km
    t = from_origin(4_200_000, 3_800_000, 100, 100)
    _tif(d / "natura.tif", (24_000, 15_000), "uint8", t, 3035, natura)
    return cesta_a.Vstupy(more, breh, d / "gebco.nc", d / "natura.tif", d / "lode.tif")


def _lode(svet, pravidla):
    """Vadné hodnoty podle pravidla; jinde přesně práh, který model nevylučuje.

    Pravidlo smí místo ano/ne vrátit přímo hodnoty."""
    tvar, t, vyrezy = _stupne(0.005)
    kusy = []
    for z, (r, sl, u, v) in vyrezy.items():
        d = pravidla[z](u, v)
        kusy.append((r, sl, np.where(d, 30_000_000, PRAH) if d.dtype == bool else d))
    return _tif(svet.lode, tvar, "int32", t, 4326, kusy, nodata=2**31 - 1)


def _emodnet(svet, hodnoty, jmeno="em.tif"):
    """Kilometrová mapa; hodnoty jsou funkce u, v pro každou zemi."""
    kusy = []
    for z, (x, y) in ROHY.items():
        u, v = np.meshgrid(np.arange(-20, 120) + 0.5, 120 - np.arange(140) - 0.5)
        pole = np.broadcast_to(hodnoty[z](u, v), u.shape)
        kusy.append((3800 - y // KM - 120, x // KM - 20 - 4200, pole))
    t = from_origin(4_200_000, 3_800_000, 1000, 1000)
    cesta = svet.lode.with_name(jmeno)
    return _tif(cesta, (2400, 1500), "float32", t, 3035, kusy, vypln=-9999, nodata=-9999)


def _obe_cesty(svet, lode, emodnet):
    a, b = {}, {}
    _lode(svet, lode)
    em = [_emodnet(svet, emodnet)]
    breh = svet.breh.union_all()
    for z in ROHY:
        q = cesta_a.bunky(svet, z, lode=True)
        q |= dict(r=cesta_a.rusnost(em, q["x"], q["y"]), druhy_w=q["w"], druhy_a=q["a"])
        a[z] = q | {n: q[n].sum(0) for n in "wan"}
        p = cesta_b.body(svet.more.loc[z], breh, svet.gebco, svet.natura, svet.lode)
        r = cesta_b.rusnost(em, p["x"], p["y"])
        b[z] = p | dict(w=p["w"].any(0), druhy_w=p["w"], r=r)
    return a, b


@pytest.fixture(scope="module")
def pruhy(svet):
    """Dánsko: vadný pruh 50–80 km, rušný pruh 55–95 km (rušnost 100).
    Řecko: vadný i rušný pruh 10–20 km (rušnost 50)."""
    return _obe_cesty(
        svet,
        {"DK": lambda u, v: (v > 50) & (v < 80), "GR": lambda u, v: (v > 10) & (v < 20)},
        {
            "DK": lambda u, v: np.where((v > 55) & (v < 95), 100, 1),
            "GR": lambda u, v: np.where((v > 10) & (v < 20), 50, 1),
        },
    )


def test_plocha_po_druzich(pruhy, svet):
    # Hloubka má čtverečky asi 0,5 × 0,9 km, proto hranice hloubek nejsou přesně
    # na 60 a 80 km. Cesta B se srovnává s výpočtem po 50 m z téhož souboru.
    a, b = pruhy
    with xr.open_dataset(svet.gebco) as ds:
        vyska = ds.elevation.values
    for z, (x0, y0) in ROHY.items():
        u, v = np.meshgrid(np.arange(0.025, 100, 0.05), np.arange(10.025, 100, 0.05))
        lon, lat = Z_LAEA.transform(x0 + u * KM, y0 + v * KM)
        h = vyska[((lat - 33) * 120).astype(int), ((lon - 7) * 120).astype(int)]
        melke, hlubsi = h >= -60, (h < -60) & (h >= -1000)
        jemne = [(m * 0.05**2).sum() for m in (melke & (u <= 30), melke & (u > 30), hlubsi)]
        km2 = (b[z]["druhy_w"] * b[z]["km2"]).sum(1)
        np.testing.assert_allclose(jemne, [2700, 2700, 1800], rtol=0.02)
        np.testing.assert_allclose(km2, jemne, rtol=0.006)
        np.testing.assert_allclose(a[z]["druhy_w"].sum(1), jemne, rtol=0.02)
        assert b[z]["druhy_w"].sum(0).max() == 1  # druhy se nepřekrývají
        assert a[z]["more"].sum() == pytest.approx(10_000, rel=0.005)
    np.testing.assert_allclose(a["DK"]["druhy_a"].sum(1), [900, 900, 600], rtol=0.03)


def test_lem_atlite(pruhy, svet):
    # atlite nahradí čtverečky hloubky se středem za hranicí země hodnotou
    # −1 000 m, a ta plovoucím větrníkům vyhovuje. Podél 90 km hluboké hranice
    # tak vznikne lem. Je to vlastnost modelu; bez lemu se cesty shodnou.
    for z in ROHY:
        s_lemem = pruhy[0][z]["druhy_w"].sum(1)
        bez = cesta_a.bunky(svet, z, lode=True, lem=False)
        b = (pruhy[1][z]["druhy_w"] * pruhy[1][z]["km2"]).sum(1)
        assert 10 < s_lemem[2] - bez["w"][2].sum() < 90 * 0.6
        np.testing.assert_allclose(bez["w"].sum(1), b, rtol=0.006)
        a_b = (pruhy[1][z]["druhy_w"] * pruhy[1][z]["km2"] * pruhy[1][z]["nad"]).sum()
        assert bez["a"].sum() == pytest.approx(a_b, rel=0.01)


def _hf(a, b, zeme, prah=3):
    """Rozlišení z cesty A a B vedle sebe."""
    return (
        cesta_a.rozliseni(*(a[zeme][n] for n in "wanr"), prah),
        cesta_b.rozliseni(b[zeme], prah),
    )


def test_hlavni_cislo_obou_cest(pruhy):
    # Dánsko: rušný pruh 40 × 80 = 3 200, vyloučeno z něj 25 × 80, H = 0,625;
    # klidné moře 4 000, vyloučeno 5 × 80, F = 0,1. Řecko: H = 1, F = 0.
    # Lodní mapa je tu nenulová všude, kontrola proto dá nulu.
    for v in _hf(*pruhy, "DK"):
        assert v["HF"] == pytest.approx(0.525, abs=0.01)
        assert v["prinos"] == pytest.approx(0.525, abs=0.01)
        assert v["rusne_proc_W"] == pytest.approx(44.4, abs=0.5)
    for v in _hf(*pruhy, "GR"):
        assert v["HF"] == pytest.approx(1, abs=0.03)
    v = _hf(*pruhy, "DK")[0]
    assert (v["H"], v["F"]) == (pytest.approx(0.625, abs=0.01), pytest.approx(0.1, abs=0.01))
    assert v["klidne_vyloucene_km2"] == pytest.approx(400, rel=0.03)
    assert v["rusne_propustene_km2"] == pytest.approx(1200, rel=0.03)
    # nad nejvyšší rušností není žádné rušné moře
    assert all(v["HF"] is None for v in _hf(*pruhy, "DK", prah=101))


def test_popisna_cisla(pruhy):
    # A 2 400 a 800, E 3 200 a 0; při stejném procentu by obě země měly 1 600.
    # Shoda v Dánsku: S = 0,75 × 25/30, náhoda 1/3, K = 0,4375.
    v = cesta_a.porovnani(pruhy[0])
    assert v["DK"]["A_km2"] == pytest.approx(2400, rel=0.01)
    assert v["GR"]["A_km2"] == pytest.approx(800, rel=0.02)
    assert v["DK"]["D_km2"] == pytest.approx(-800, abs=30)
    assert v["DK"]["D_km2"] == pytest.approx(-v["GR"]["D_km2"], abs=1e-6)
    assert v["DK"]["D0_km2"] == pytest.approx(-1600, abs=30)
    assert v["GR"]["D_GW"] == pytest.approx(1.6, abs=0.06)
    assert v["DK"]["K"] == pytest.approx(0.4375, abs=0.015)
    assert v["GR"]["K"] > 0.95


def _nahodne(p_lod, p_nad, seed):
    """Hodnoty lodní mapy; p_lod a p_nad jsou dvojice (rušný pruh v > 50, zbytek).

    p_lod = pravděpodobnost nenulové hodnoty, p_nad = že je nenulová nad prahem."""
    rng = np.random.default_rng(seed)

    def pravidlo(u, v):
        lod = rng.random(u.shape) < np.where(v > 50, *p_lod)
        nad = rng.random(u.shape) < np.where(v > 50, *p_nad)
        return np.where(lod, np.where(nad, 30_000_000, 500), 0).astype("int32")

    return dict.fromkeys(ROHY, pravidlo)


RUSNY_SEVER = {
    "DK": lambda u, v: np.where(v > 50, 10 + v, 1 + v / 100),
    "GR": lambda u, v: np.where(v > 50, 10 + v, 1 + v / 100),
}


def test_cisla_bez_informace_nemaji_prinos(svet):
    # Lodě jsou v rušném moři častěji (0,8 proti 0,3), velikost čísla je náhodná.
    a, b = _obe_cesty(svet, _nahodne((0.8, 0.3), (0.5, 0.5), 1), RUSNY_SEVER)
    for z in ROHY:
        for v in _hf(a, b, z):
            assert v["HF"] == pytest.approx(0.25, abs=0.02)
            assert v["prinos"] == pytest.approx(0, abs=0.02)
            L = 100 * a[z]["a"].sum() / a[z]["w"].sum()
            assert zaver.verdikt(L, v) == zaver.JEN_LODE
        assert cesta_a.porovnani(a)[z]["K"] > 0.1  # K by tu klamalo


def test_cisla_s_informaci_maji_prinos(svet):
    # H = 0,8 × 0,9, F = 0,3 × 0,2; rušné W 50 × 80 = 4 000, klidné 40 × 80 = 3 200
    a, b = _obe_cesty(svet, _nahodne((0.8, 0.3), (0.9, 0.2), 2), RUSNY_SEVER)
    dil = (4000 * 0.72 + 3200 * 0.06) / (4000 * 0.8 + 3200 * 0.3)
    for z in ROHY:
        for v in _hf(a, b, z):
            assert v["HF"] == pytest.approx(0.66, abs=0.02)
            assert v["prinos"] == pytest.approx(0.66 - dil * 0.5, abs=0.02)
        assert (a[z]["a"] <= a[z]["n"]).all()


def test_nahodne_vyloucene_dilky_daji_nulu(svet):
    # Stejné procento v obou zemích a různá rušnost: D je velké, ale stejné jako
    # D0, takže mapa žádnou zemi nezvýhodňuje. Tohle byla chyba původního plánu.
    rng = np.random.default_rng(1)
    a, b = _obe_cesty(
        svet,
        dict.fromkeys(ROHY, lambda u, v: rng.random(u.shape) < 0.4),
        {"DK": lambda u, v: 1 + v / 10, "GR": lambda u, v: v / 20},
    )
    d = cesta_a.porovnani(a)
    for z in ROHY:
        assert d[z]["L_proc"] == pytest.approx(40, abs=1)
        assert abs(d[z]["D_proc_W"]) > 15
        assert d[z]["D_proc_W"] == pytest.approx(d[z]["D0_proc_W"], abs=1)
        assert d[z]["K"] == pytest.approx(0, abs=0.03)
        assert d[z]["K_strop"] < 0.7  # zrnitost sama omezí dosažitelnou shodu
        for v in _hf(a, b, z):
            assert v["HF"] == pytest.approx(0, abs=0.03)
            assert zaver.verdikt(40, v) == zaver.NEROZLISI


def test_chybejici_hodnota_lodni_mapy_neni_provoz(svet):
    a, b = _obe_cesty(
        svet,
        dict.fromkeys(ROHY, lambda u, v: np.where(v > 50, 2**31 - 1, 0).astype("int32")),
        RUSNY_SEVER,
    )
    for z in ROHY:
        assert a[z]["a"].sum() == a[z]["n"].sum() == 0
        assert not b[z]["nad"].any() and not b[z]["nenula"].any()


def test_rozdeleni_na_oblasti_plochu_skoro_nemeni(svet):
    _lode(svet, {z: lambda u, v: (v > 50) & (v < 80) for z in ROHY})
    w, a = cesta_a.po_oblastech(svet, "DK")
    assert (w, a) == (pytest.approx(7200, rel=0.02), pytest.approx(2400, rel=0.02))


def test_rusnost_prumer_roku_a_mimo_pokryti(svet):
    x0, y0 = ROHY["DK"]
    cesty = [
        _emodnet(svet, dict.fromkeys(ROHY, f), jmeno)
        for jmeno, f in {
            "r1.tif": lambda u, v: np.where(u < 50, 4, -9999),
            "r2.tif": lambda u, v: np.where(v < 50, 0, -9999),
        }.items()
    ]
    x = x0 // KM + np.array([10, 10, 90, 90, 500])
    y = y0 // KM + np.array([10, 90, 10, 90, 10])
    ceka = [2, 4, 0, np.nan, np.nan]
    np.testing.assert_array_equal(cesta_a.rusnost(cesty, x, y), ceka)
    np.testing.assert_array_equal(
        cesta_b.rusnost(cesty, (x + 0.5) * KM, (y + 0.5) * KM), ceka
    )


def test_opacna_mapa_ma_zapornou_shodu():
    w, r = np.ones(10), np.arange(10.0)
    v = cesta_a.shoda(w, (r < 4).astype(float), r)
    assert v["S"] == 0 and v["K"] == pytest.approx(-2 / 3)


def test_plocha_dilku_na_elipsoidu():
    g = pyproj.Geod(ellps="WGS84")
    for lat in (35.0, 57.0):
        lon = np.r_[np.linspace(0, 0.005, 20), np.linspace(0.005, 0, 20)]
        sirka = np.r_[np.full(20, lat - 0.0025), np.full(20, lat + 0.0025)]
        ceka = abs(g.polygon_area_perimeter(lon, sirka)[0]) / 1e6
        assert cesta_b.plocha_dilku(lat) == pytest.approx(ceka, rel=1e-5)


def test_poradova_cisla_a_skutecne_pocty():
    # čtyři prokládané řady od jihu proti náhodným počtům
    n = 40_000
    radek = 5000 - np.arange(n) // 20
    sloupec = np.arange(n) % 20
    rady = np.arange(n) // 4 + 1
    pocty = np.random.default_rng(2).geometric(0.0005, n)
    zam = np.random.default_rng(3).permutation(n)
    r, h = pricina.od_jihu(radek[zam], sloupec[zam], rady[zam])
    posun = np.random.default_rng(4).integers(1000, 2000, n)
    assert h[:8].tolist() == [1, 1, 1, 1, 2, 2, 2, 2]
    assert pricina.podil_nasledniku(r, h) > 0.99
    assert pricina.podil_nasledniku(r, h, posun=posun) < 0.01
    r, h = pricina.od_jihu(radek, sloupec, pocty)
    bez, s = pricina.podil_nasledniku(r, h), pricina.podil_nasledniku(r, h, posun=posun)
    assert bez < 3 * s + 0.1


def test_skok_najde_jen_skutecny_skok():
    rng = np.random.default_rng(5)
    sirka = rng.uniform(34, 41.5, 400_000)
    vaha = np.ones(len(sirka))
    s_nim = rng.random(len(sirka)) < np.where(sirka >= 36, 0.45, 0.15)
    bez = rng.random(len(sirka)) < 0.1 + 0.05 * (sirka - 34)
    v = pricina.skok(sirka, vaha, s_nim)
    assert v["skok"] == pytest.approx(0.3, abs=0.05) and v["skok"] > v["nejvetsi_jiny"]
    assert v["srovnani"] == 126
    v = pricina.skok(sirka, vaha, bez)
    assert v["skok"] < 0.05


def test_dopad_se_bez_povoleni_nespusti(svet):
    with pytest.raises(RuntimeError):
        cesta_a.bunky(replace(svet, lode=None), "DK", lode=True)
    with pytest.raises(SystemExit):
        zkouska.main(["dopad"])


@pytest.mark.parametrize(
    "L, rusne, hf, prinos, ceka",
    [
        (2.9, 0.5, None, None, zaver.SKORO_NEMENI),
        (3, 0.9, 0.5, 0.5, None),
        (3, 99.1, 0.5, 0.5, None),
        (3, 1, 0.19, 0.5, zaver.NEROZLISI),
        (3, 50, -0.4, 0, zaver.NEROZLISI),
        (3, 50, 0.2, 0.09, zaver.JEN_LODE),
        (3, 50, 0.2, 0.1, zaver.SLEDUJE),
    ],
)
def test_radky_tabulky(L, rusne, hf, prinos, ceka):
    assert zaver.verdikt(L, dict(rusne_proc_W=rusne, HF=hf, prinos=prinos)) == ceka


def test_pevnost_a_pokracovani():
    s, n = zaver.SLEDUJE, zaver.NEROZLISI
    assert zaver.zaver(s, {"x": s, "y": None})["zaver"] == s
    v = zaver.zaver(s, {"x": s, "y": n})
    assert (v["zaver"], v["pevny"], v["jinak_vyslo"]) == (zaver.ZALEZI, False, {"y": n})
    assert not zaver.zaver(None, {"x": s})["pevny"]
    assert zaver.pokracovat([(2, 0.5), (3, 0.05)])
    assert not zaver.pokracovat([(2, 0.5), (30, 0.04), (30, None)])


@pytest.fixture
def dopad(svet, tmp_path, monkeypatch):
    """Druhá část na umělém světě; vrací funkci, která ji spustí a přečte výsledek."""
    data = tmp_path / "data"
    data.mkdir()
    (data / "vstup.zip").write_bytes(b"umely vstup")
    sha = hashlib.sha256(b"umely vstup").hexdigest()
    _lode(svet, dict.fromkeys(ROHY, lambda u, v: (v > 50) & (v < 80)))
    em = [
        _emodnet(svet, dict.fromkeys(ROHY, lambda u, v, k=k: v / 12 + k / 10), f"{k}.tif")
        for k in range(4)
    ]
    radek = np.repeat(np.arange(99, -1, -1), 13)
    for jmeno, h in dict(
        TADY=tmp_path,
        DATA=data,
        MEZI=tmp_path / "mezi",
        OTISKY={"vstup.zip": (None, sha)},
        ropa=lambda: (radek, np.tile(pricina.ZACATEK, 100)),
        vstupy=lambda lode: svet,
        emodnet=lambda: em,
    ).items():
        monkeypatch.setattr(zkouska, jmeno, h)
    (tmp_path / "vysledek.json").write_text("starý výsledek")

    def spust():
        try:
            zkouska.main(["dopad", "--povolit-dopad"])
        except SystemExit as e:
            assert str(e).startswith("STOP")
        return json.loads((tmp_path / "vysledek.json").read_text())

    return spust


def test_cely_dopad_na_umelem_svete(dopad):
    # Rušné (od 34. km) je 66 × 80 z 90 × 80, vyloučený pruh leží celý v něm.
    v = dopad()
    for z in ROHY:
        s = v["země"][z]
        assert s["hlavní"]["L_proc"] == pytest.approx(33.3, abs=0.7)
        assert s["hlavní"]["H"] == pytest.approx(30 / 66, abs=0.015)
        assert s["hlavní"]["F"] == pytest.approx(0, abs=0.01)
        assert s["varianty"]["cesta B"]["HF"] == pytest.approx(s["hlavní"]["HF"], abs=0.015)
        assert abs(s["popis"]["D_proc_W"]) < 1  # obě země jsou stejné
        assert s["závěr"]["hlavni"] == zaver.SLEDUJE
        assert s["závěr"]["pevny"]
        # při prahu 0,25 a 1 je rušné všechno, při 10 nic: verdikt se nedává
        assert s["závěr"]["bez_verdiktu"] == ["práh 0.25", "práh 1", "práh 10"]
        assert set(s["varianty"]) == {
            "práh 0.25", "práh 1", "práh 10", "rok 2017", "rok 2018", "rok 2019",
            "rok 2020", "cesta B",
        }  # fmt: skip
    assert v["počítat další země"] is False


def _zmen_body(monkeypatch, zmena):
    puvodni = cesta_b.body
    monkeypatch.setattr(cesta_b, "body", lambda *a: zmena(puvodni(*a)))


def test_stop_pri_neshode_cest_u_w(dopad, monkeypatch):
    _zmen_body(monkeypatch, lambda p: p | dict(km2=p["km2"] * 1.2))
    v = dopad()
    assert list(v) == ["STOP"] and "u W" in v["STOP"]


def test_stop_pri_neshode_cest_jen_u_a(dopad, monkeypatch):
    # každý desátý vyloučený bod zmizí: 3,3 % W, W samo se nezmění
    def zmena(p):
        return p | dict(nad=p["nad"] & (np.arange(len(p["nad"])) % 10 != 0))

    _zmen_body(monkeypatch, zmena)
    v = dopad()
    assert list(v) == ["STOP"] and "u A" in v["STOP"]


def test_stop_pri_jine_ropne_rade(dopad, monkeypatch):
    monkeypatch.setattr(zkouska, "ropa", lambda: (np.arange(20), np.arange(20)))
    assert list(dopad()) == ["STOP"]


def test_stop_pri_jinem_souboru(dopad):
    (zkouska.DATA / "vstup.zip").write_bytes(b"useknuty")
    v = dopad()
    assert list(v) == ["STOP"] and "otisk" in v["STOP"]


def test_stop_pri_nizkem_pokryti(dopad, svet, monkeypatch):
    dira = {
        "DK": lambda u, v: np.where(v < 25, -9999, 5),
        "GR": lambda u, v: v,
    }
    em = [_emodnet(svet, dira, "dira.tif")] * 4
    monkeypatch.setattr(zkouska, "emodnet", lambda: em)
    v = dopad()
    assert list(v) == ["STOP"] and "DK" in v["STOP"]


def test_preruseni_nenecha_zadny_vysledek(dopad, monkeypatch):
    def pad(*_):
        raise KeyboardInterrupt

    monkeypatch.setattr(cesta_b, "body", pad)
    with pytest.raises(KeyboardInterrupt):
        dopad()
    assert not (zkouska.TADY / "vysledek.json").exists()


def test_useknuty_mezivysledek_nedostane_konecne_jmeno(tmp_path):
    cil = tmp_path / "x.npz"
    with pytest.raises(KeyboardInterrupt):
        with zkouska.nove(cil) as cast:
            cast.write_bytes(b"pul")
            raise KeyboardInterrupt
    assert not cil.exists()
    with zkouska.nove(cil) as cast:
        cast.write_bytes(b"cele")
    assert cil.read_bytes() == b"cele"
