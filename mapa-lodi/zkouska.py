"""Zkouška podle PLAN.md: Dánsko a Řecko.

uv run python zkouska.py kontrola                   první část, bez lodní vrstvy
uv run python zkouska.py dopad --povolit-dopad      druhá část, až na pokyn

Vstupy stahuje stahni.sh. Mezivýsledky jsou v data/mezi/.
"""

import argparse
import hashlib
import inspect
import json
import time
import zipfile
from contextlib import contextmanager
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
import shapely
from rasterio.windows import Window, from_bounds

import cesta_a
import cesta_b
import pricina
import tvary
import zaver

TADY = Path(__file__).parent
DATA = TADY / "data"
MEZI = DATA / "mezi"
ZEME = ("DK", "GR")
ROKY = (2017, 2018, 2019, 2020)
PRAH_RUSNOSTI = 3  # hodin na km² za měsíc
JINE_PRAHY = (0.25, 1, 10)

# (MD5 podle zdroje, SHA-256 souboru, se kterým se počítá). MD5 uvádí Zenodo a
# archiv PyPSA. U ropné vrstvy a EMODnetu ho zdroj nemá.
OTISKY = {
    "shipdensity_global.zip": (
        "e8f98c56fa1306225b81558c0a23da21",
        "bbfd60d7a35e81541c4922e31b03676ec7eebf09edc131cf2e95f15bdb8be8d0",
    ),
    "GEBCO_2014_2D.nc": (
        "c3da054001325a4dd7f38644710915f3",
        "3b4a9d5c8de1666a6a63a59a18109b99de4afe2fabfced6521644f52c1cbd95b",
    ),
    "World_EEZ_v12_20231025_LR.zip": (
        "1f3903992291fa90aa35bee579b456b5",
        "5be66b2b2038b489ee9ad1675ae9c1ef3ac7b10fa016e6a6e8796fb37d31e55a",
    ),
    "natura.tiff": (
        "9d8381e6d370032802313fa7e26d0b16",
        "509d1b75f79177e9d63ed62431586969e2df40fc7a7fb86a580a62bcfccf256d",
    ),
    "ref-nuts-2021-01m.geojson.zip": (
        "2faf67d50bf9377e64879e896e096b8b",
        "cb73e1d621ad02d9b9edcbe339232e964bf5301a85325a154273918686090e0b",
    ),
    "ShipDensity_OilGas.zip": (
        None,
        "ba2d2e4135d1f0a79c7765c2069212876ce78f4b8119b144d848161dfc1d0a12",
    ),
    "EMODnet_HA_Vessel_Density_allAvg.zip": (
        None,
        "b110fe99cf54bb685324a849be17bd689eb357d12614670cb77dd7046654231f",
    ),
}


LODE = "shipdensity_global.zip"
ROPA = "ShipDensity_OilGas.zip"
EMODNET = "EMODnet_HA_Vessel_Density_allAvg.zip"
EEZ = "World_EEZ_v12_20231025_LR.zip"
NUTS = "ref-nuts-2021-01m.geojson.zip"


class Stop(Exception):
    """Porušená podmínka z oddílu 9 a změny 7 v PLAN.md."""


def otisk_kodu(*casti) -> str:
    zdroj = "".join(inspect.getsource(c) for c in casti)
    return hashlib.sha256(zdroj.encode()).hexdigest()[:10]


def otisk_vstupu(*jmena) -> str:
    return hashlib.sha256("".join(OTISKY[j][1] for j in jmena).encode()).hexdigest()[:10]


@contextmanager
def nove(cil: Path):
    """Zápis pod dočasným jménem; konečné jméno dostane jen hotový soubor."""
    docasny = cil.with_name("cast_" + cil.name)
    docasny.unlink(missing_ok=True)
    yield docasny
    docasny.rename(cil)


def zapis(jmeno, obsah):
    text = json.dumps(obsah, ensure_ascii=False, indent=1, default=float)
    with nove(TADY / jmeno) as cast:
        cast.write_text(text + "\n")
    print(text)


def vsizip(jmeno, konec):
    cesta = DATA / jmeno
    with zipfile.ZipFile(cesta) as z:
        nazev = next(n for n in z.namelist() if n.lower().endswith(konec.lower()))
    return f"/vsizip/{cesta}/{nazev}"


def emodnet(roky=ROKY):
    """Rozbalené roční mapy všech lodí; rozbalí je při prvním použití."""
    with zipfile.ZipFile(DATA / EMODNET) as z:
        out = []
        for rok in roky:
            n = [n for n in z.namelist() if str(rok) in n and n.lower().endswith(".tif")]
            if len(n) != 1:
                raise ValueError(f"EMODnet {rok}: čekal jsem jeden soubor, je {n}")
            cil = MEZI / f"emodnet_{rok}_{otisk_vstupu(EMODNET)}.tif"
            if not cil.exists():
                with nove(cil) as cast:
                    cast.write_bytes(z.read(n[0]))
            out.append(cil)
    return out


def nacti_tvary():
    kod = otisk_kodu(tvary) + otisk_vstupu(EEZ, NUTS)
    more, breh = MEZI / f"more_{kod}.gpkg", MEZI / f"breh_{kod}.gpkg"
    if not (more.exists() and breh.exists()):
        m = tvary.more_zemi(vsizip(EEZ, "lowres.gpkg"))
        b = tvary.breh_zemi(
            vsizip(NUTS, "RG_01M_2021_4326_LEVL_3.geojson"), m
        )
        orez = gpd.GeoSeries(
            [tvary.orez(m, z).iloc[0] for z in ZEME], index=ZEME, crs=m.crs
        )
        with nove(more) as cast:
            orez.rename_axis("name").to_frame("geometry").reset_index().to_file(cast)
        with nove(breh) as cast:
            b.to_file(cast)
    return gpd.read_file(more).set_index("name").geometry, gpd.read_file(breh)


def vstupy(lode: bool):
    more, breh = nacti_tvary()
    return cesta_a.Vstupy(
        more,
        breh,
        DATA / "GEBCO_2014_2D.nc",
        DATA / "natura.tiff",
        lode_vyrez() if lode else None,
    )


def lode_vyrez() -> Path:
    """Výřez lodní mapy přímo ze ZIPu (rozbalená by měla asi 10 GB)."""
    cil = MEZI / f"lode_vyrez_{otisk_kodu(lode_vyrez)}{otisk_vstupu(LODE)}.tif"
    if cil.exists():
        return cil
    z, j, v, s = tvary.VYREZ
    with rasterio.open(vsizip(LODE, ".tif")) as f:
        okno = from_bounds(z - 0.5, j - 0.5, v + 0.5, s + 0.5, f.transform)
        okno = okno.round_offsets().round_lengths()
        profil = f.profile | dict(
            width=okno.width, height=okno.height, transform=f.window_transform(okno),
            compress="deflate", tiled=True, blockxsize=512, blockysize=512,
        )  # fmt: skip
        with nove(cil) as cast, rasterio.open(cast, "w", **profil) as g:
            for r in range(0, okno.height, 512):
                h = min(512, okno.height - r)
                odkud = Window(okno.col_off, okno.row_off + r, okno.width, h)
                g.write(f.read(1, window=odkud), 1, window=Window(0, r, okno.width, h))
    return cil


def ropa() -> tuple[np.ndarray, np.ndarray]:
    """(řádek, hodnota) nenulových míst ropné vrstvy od jihu k severu."""
    cil = MEZI / f"ropa_{otisk_kodu(ropa)}{otisk_vstupu(ROPA)}.npz"
    if not cil.exists():
        casti = []
        with rasterio.open(vsizip(ROPA, ".tif")) as f:
            for r in range(0, f.height, 500):
                h = min(500, f.height - r)
                d = f.read(1, window=Window(0, r, f.width, h))
                i, k = np.nonzero((d > 0) & (d != f.nodata))
                casti.append((i + r, k, d[i, k]))
        radek, sloupec, hodnota = map(np.concatenate, zip(*casti))
        with nove(cil) as cast:
            np.savez_compressed(cast, radek=radek, sloupec=sloupec, hodnota=hodnota)
    d = np.load(cil)
    return pricina.od_jihu(d["radek"], d["sloupec"], d["hodnota"])


def bunky(v, zeme, lem):
    """cesta_a.bunky s lodní vrstvou, uložené na disk."""
    kod = otisk_kodu(cesta_a, tvary, lode_vyrez) + otisk_vstupu(*OTISKY)
    cil = MEZI / f"bunky_{zeme}_{'lem' if lem else 'bez_lemu'}_{kod}.npz"
    if not cil.exists():
        with nove(cil) as cast:
            np.savez_compressed(cast, **cesta_a.bunky(v, zeme, lode=True, lem=lem))
    return dict(np.load(cil))


def over_otisky() -> dict:
    out = {}
    for jmeno, (md5, sha256) in OTISKY.items():
        cesta = DATA / jmeno
        if not cesta.exists():
            raise Stop(f"chybí soubor {jmeno}")
        with open(cesta, "rb") as f:
            s = hashlib.file_digest(f, "sha256").hexdigest()
        with open(cesta, "rb") as f:
            m = hashlib.file_digest(f, "md5").hexdigest()
        if s != sha256 or md5 not in (None, m):
            raise Stop(f"nesedí otisk souboru {jmeno}")
        out[jmeno] = dict(
            bajtu=cesta.stat().st_size, sha256=s, otisk_zdroje=md5 is not None
        )
    return out


def over_ropu(hodnota):
    if hodnota[: len(pricina.ZACATEK)].tolist() != pricina.ZACATEK:
        raise Stop("ropná vrstva nezačíná očekávanou řadou")


def over_pokryti(zeme, q, r):
    for nazev, km2 in (("moře", q["more"]), ("W", q["w"].sum(0))):
        proc = 100 * km2[np.isfinite(r)].sum() / km2.sum()
        if not proc >= 90:
            raise Stop(f"{zeme}: EMODnet pokrývá jen {proc:.1f} % ({nazev})")


def over_cesty(zeme, bez_lemu, b, co) -> dict:
    """Rozdíl cest v % W, `co` je W, nebo W a A. Mez je 1 %."""
    v_b = b["km2"] * b["w"].any(0)
    W = bez_lemu["w"].sum()
    rozdil = {"W": 100 * (v_b.sum() - W) / W}
    if "A" in co:
        rozdil["A"] = 100 * ((v_b * b["nad"]).sum() - bez_lemu["a"].sum()) / W
    for n, d in rozdil.items():
        if not abs(d) <= 1:
            raise Stop(f"{zeme}: cesty se u {n} liší o {d:.2f} % W, mez je 1 %")
    return rozdil


def popis_rastru(cesta):
    with rasterio.open(cesta) as f:
        return dict(
            rozmer=[f.width, f.height],
            typ=f.dtypes[0],
            crs=str(f.crs.to_epsg()) if f.crs else None,
            krok=[f.transform.a, f.transform.e],
            rozsah=[round(b, 4) for b in f.bounds],
            nodata=f.nodata,
        )


def body_b(v, lode):
    breh = v.breh.to_crs(3035).union_all()
    return {
        z: cesta_b.body(v.more.loc[z], breh, v.gebco, v.natura, v.lode if lode else None)
        for z in ZEME
    }


def rozdil_druhu(p, q):
    """Rozdíl W cesty B proti cestě A po druzích větrníků, %."""
    return (100 * ((p["km2"] * p["w"]).sum(1) / q["w"].sum(1) - 1)).tolist()


def kontrola():
    casy, t = {}, time.time()

    def stopky(nazev):
        nonlocal t
        casy[nazev], t = round(time.time() - t, 1), time.time()

    vysl = {"soubory": over_otisky()}
    stopky("otisky")
    vyrez = lode_vyrez()
    stopky("výřez lodní mapy")
    _, h = ropa()
    over_ropu(h)
    stopky("ropná vrstva")
    em = emodnet()
    v = vstupy(lode=False)
    stopky("EMODnet a tvary")

    vysl["rastry"] = {
        "lodní mapa, celek": popis_rastru(vsizip("shipdensity_global.zip", ".tif")),
        "lodní mapa, výřez": popis_rastru(vyrez),
        "GEBCO": popis_rastru(v.gebco),
        "Natura": popis_rastru(v.natura),
        **{c.stem: popis_rastru(c) for c in em},
    }
    with rasterio.open(vyrez) as f:
        d = f.read(1)
        bez_hodnoty = d == f.nodata
    vysl["lodní mapa, hodnoty"] = dict(
        zapornych=int((d < 0).sum()),
        bez_hodnoty=int(bez_hodnoty.sum()),
        nenulovych=int(((d > 0) & ~bez_hodnoty).sum()),
    )
    vysl["ropná vrstva"] = dict(
        nenulovych=len(h), zacatek=h[: len(pricina.ZACATEK)].tolist()
    )
    stopky("technický popis")

    a, bez = {}, {}
    for z in ZEME:
        a[z] = cesta_a.bunky(v, z, lode=False)
        bez[z] = cesta_a.bunky(v, z, lode=False, lem=False)
    stopky("cesta A s lemem a bez lemu")
    b = body_b(v, lode=False)
    stopky("cesta B")
    vysl["země"] = {}
    for z in ZEME:
        q, p = a[z], b[z]
        w = q["w"].sum(0)
        r = cesta_a.rusnost(em, q["x"], q["y"])
        over_pokryti(z, q, r)
        kryte = np.isfinite(r)
        nuly = {
            rok: 100 * w[cesta_a.rusnost([c], q["x"], q["y"]) == 0].sum() / w.sum()
            for rok, c in zip(ROKY, em)
        }
        vysl["země"][z] = dict(
            more_km2=q["more"].sum(),
            more_rozdil_cest_proc=100 * (p["km2"].sum() / q["more"].sum() - 1),
            pokryti_more_proc=100 * q["more"][kryte].sum() / q["more"].sum(),
            pokryti_W_proc=100 * w[kryte].sum() / w.sum(),
            EMODnet_nuly_ve_W_proc=nuly,
            EMODnet_nejvyssi=r[kryte].max(),
            W_rozdil_cest_bez_lemu_proc=over_cesty(z, bez[z], p, "W")["W"],
            W_rozdil_cest_bez_lemu_po_druzich_proc=rozdil_druhu(p, bez[z]),
            W_rozdil_cest_s_lemem_po_druzich_proc=rozdil_druhu(p, q),
        )
    vysl["časy_s"] = casy
    zapis("kontrola_vstupu.json", vysl)


def sectene(q, rusnost, druhy=slice(None)) -> dict:
    """Pole w, a, n sečtená přes druhy větrníků, jen čtverce s pokrytím EMODnetu."""
    ok = np.isfinite(rusnost)
    s = {n: q[n][druhy].sum(0)[ok] for n in ("w", "a", "n")}
    return s | dict(r=rusnost[ok])


def L_a_rozliseni(s, prah=PRAH_RUSNOSTI) -> dict:
    W = s["w"].sum()
    o = cesta_a.rozliseni(**s, prah=prah)
    return dict(W_km2=W, L_proc=100 * s["a"].sum() / W) | o


def vysledek_zeme(v, z, q, p, em) -> dict:
    """Výsledek jedné země z čtverců cesty A (q, s lemem) a bodů cesty B (p)."""
    r = cesta_a.rusnost(em, q["x"], q["y"])
    k = sectene(q, r)
    hlavni = L_a_rozliseni(k)
    varianty = {f"práh {t}": L_a_rozliseni(k, t) for t in JINE_PRAHY}
    roky = [cesta_a.rusnost([c], q["x"], q["y"]) for c in em]
    for rok, x in zip(ROKY, roky):
        varianty[f"rok {rok}"] = L_a_rozliseni(sectene(q, x))
    rb = cesta_b.rusnost(em, p["x"], p["y"])
    ok = np.isfinite(rb)
    body = {n: p[n][ok] for n in ("km2", "nad", "nenula")}
    body |= dict(w=p["w"].any(0)[ok], r=rb[ok])
    varianty["cesta B"] = dict(
        W_km2=body["km2"][body["w"]].sum()
    ) | cesta_b.rozliseni(body, PRAH_RUSNOSTI)

    # shoda let: rok 2020 vybere plochu A, hodnotí se rokem 2017
    ok = np.isfinite(roky[0]) & np.isfinite(roky[-1])
    w, A = q["w"].sum(0)[ok], q["a"].sum(0)[ok].sum()
    vyber = w * cesta_a.nejrusnejsi(w, roky[-1][ok], A)
    w_ob, a_ob = cesta_a.po_oblastech(v, z)
    W, A = q["w"].sum(), q["a"].sum()
    return dict(
        závěr=zaver.zaver(
            zaver.verdikt(hlavni["L_proc"], hlavni),
            {n: zaver.verdikt(x["L_proc"], x) for n, x in varianty.items()},
        ),
        hlavní=hlavni,
        varianty=varianty,
        K_popis=cesta_a.shoda(k["w"], k["a"], k["r"]),
        K_EMODnet_2017_proti_2020=cesta_a.shoda(w, vyber, roky[0][ok])["K"],
        druhy={
            d: L_a_rozliseni(sectene(q, r, [i])) if q["w"][i].sum() else None
            for i, d in enumerate(cesta_a.DRUHY)
        },
        oblasti_50_km=dict(
            W_rozdil_proc_W=100 * (w_ob - W) / W, A_rozdil_proc_W=100 * (a_ob - A) / W
        ),
    )


def spocti_dopad() -> dict:
    # 1. podmínky; do konce tohoto bloku se nic neukládá mezi výsledky
    over_otisky()
    r_ropa, h_ropa = ropa()
    over_ropu(h_ropa)
    em = emodnet()
    v = vstupy(lode=True)
    q = {z: bunky(v, z, lem=True) for z in ZEME}
    r = {z: cesta_a.rusnost(em, q[z]["x"], q[z]["y"]) for z in ZEME}
    for z in ZEME:
        over_pokryti(z, q[z], r[z])
    b = body_b(v, lode=True)
    rozdil_cest = {z: over_cesty(z, bunky(v, z, lem=False), b[z], "WA") for z in ZEME}

    # 2. výsledek
    k = {z: sectene(q[z], r[z]) for z in ZEME}
    popis = cesta_a.porovnani(k)
    vysl = {"země": {}, "rozdíl cest bez lemu, % W": rozdil_cest}
    for z in ZEME:
        vysl["země"][z] = vysledek_zeme(v, z, q[z], b[z], em) | dict(popis=popis[z])
    vysl["počítat další země"] = zaver.pokracovat(
        [(s["hlavní"]["L_proc"], s["hlavní"]["F"]) for s in vysl["země"].values()]
    )
    vysl["příčina"] = popis_priciny(v, q["GR"], k, r_ropa, h_ropa)
    return vysl


def popis_priciny(v, q, k, r_ropa, h_ropa):
    """Skok na 36° v řeckém moři a podíl následníků v ropné vrstvě, jen popis."""
    with rasterio.open(v.lode) as f:
        okno = from_bounds(*v.more.loc["GR"].bounds, f.transform)
        okno = okno.round_offsets().round_lengths()
        d, t = f.read(1, window=okno, masked=True).filled(0), f.window_transform(okno)
    lon, lat = np.meshgrid(
        t.c + (np.arange(d.shape[1]) + 0.5) * t.a, t.f + (np.arange(d.shape[0]) + 0.5) * t.e
    )
    m = (d > 0) & shapely.contains_xy(v.more.loc["GR"], lon, lat)
    skoky = {"lodní mapa": pricina.skok(lat[m], np.ones(m.sum()), d[m] > cesta_a.PRAH)}
    dil = cesta_a.nejrusnejsi(
        np.concatenate([k[z]["w"] for z in ZEME]),
        np.concatenate([k[z]["r"] for z in ZEME]),
        sum(k[z]["a"].sum() for z in ZEME),
    )[-len(k["GR"]["w"]) :]
    ok = np.isfinite(cesta_a.rusnost(emodnet(), q["x"], q["y"]))
    stredy = gpd.GeoSeries(
        gpd.points_from_xy(q["x"][ok] * 1000 + 500, q["y"][ok] * 1000 + 500), crs=3035
    ).to_crs(4326)
    skoky["EMODnet"] = pricina.skok(stredy.y.to_numpy(), k["GR"]["w"], dil)
    for s in skoky.values():
        s["výjimečný"] = bool(s["skok"] > s["nejvetsi_jiny"])
    posun = np.random.default_rng(36).integers(1000, 2001, len(h_ropa))
    return dict(
        skok_36=skoky,
        podil_nasledniku=pricina.podil_nasledniku(r_ropa, h_ropa),
        podil_nasledniku_kontrola=pricina.podil_nasledniku(r_ropa, h_ropa, posun=posun),
    )


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("co", choices=["kontrola", "dopad"])
    p.add_argument("--povolit-dopad", action="store_true")
    a = p.parse_args(argv)
    if a.co == "dopad" and not a.povolit_dopad:
        raise SystemExit("Dopad se počítá až na pokyn: přidej --povolit-dopad.")
    MEZI.mkdir(parents=True, exist_ok=True)
    soubor = "kontrola_vstupu.json" if a.co == "kontrola" else "vysledek.json"
    # starý výsledek nesmí přežít přerušený ani zastavený běh
    (TADY / soubor).unlink(missing_ok=True)
    try:
        kontrola() if a.co == "kontrola" else zapis(soubor, spocti_dopad())
    except Stop as duvod:
        zapis(soubor, {"STOP": str(duvod)})
        raise SystemExit(f"STOP: {duvod}")


if __name__ == "__main__":
    main()
