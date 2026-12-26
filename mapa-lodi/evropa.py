"""Výpočet podle PLAN-EVROPA.md: všechny země modelu, které mají moře.

uv run python evropa.py kontrola                   příprava, bez lodní vrstvy
uv run python evropa.py dopad --povolit-dopad      dopad, až na pokyn

Každá země se uloží hned po dopočítání do data/mezi/evropa/. Po přerušení stačí
stejný příkaz spustit znovu, hotové země se nepočítají.
"""

import argparse
import hashlib
import json
import resource
import time
from collections import Counter
from pathlib import Path

import geopandas as gpd
import numpy as np
from shapely.geometry import box

import cesta_a
import cesta_b
import tvary
import zaver
import zkouska

# země z výchozího nastavení modelu, které mají v Marine Regions v12 moře
ZEME = (
    "AL BA BE BG DE DK EE ES FI FR GB GR HR IE IT LT LV ME NL NO PL PT RO SE SI"
).split()
# středy polí výchozí mapy počasí (−12 až 40,8 a 33 až 72) a půl pole navíc
VYREZ = (-12.15, 32.85, 40.95, 72.15)
# u malých moří je síť bodů cesty B pětkrát hustší, aby platila mez 1 %
MALE_MORE_KM2 = 5000
MIN_W_KM2 = 500  # pod touto plochou země nemá verdikt, do součtu ale patří
MIN_POKRYTI = 90


def vstupy(lode: bool):
    _, breh = zkouska.nacti_tvary()
    kod = zkouska.otisk_kodu(tvary, vstupy) + zkouska.otisk_vstupu(zkouska.EEZ)
    kod += "_" + "_".join(map(str, VYREZ))
    cil = zkouska.MEZI / f"more_evropa_{kod}.gpkg"
    if not cil.exists():
        m = tvary.more_zemi(
            zkouska.vsizip(zkouska.EEZ, "lowres.gpkg")
        )
        if set(m.index) != set(ZEME):
            raise zkouska.Stop(f"jiný seznam zemí s mořem: {sorted(set(m.index))}")
        # hustší body na okraji: rovná čára mezi dvěma body by se ve stupních a v
        # metrické mapě lišila, u severního Norska o 4 % posuzovaného moře
        ramec = box(*VYREZ).segmentize(0.05)
        orez = gpd.GeoDataFrame(
            {"name": ZEME},
            geometry=[m.loc[[z]].union_all().intersection(ramec) for z in ZEME],
            crs=m.crs,
        )
        with zkouska.nove(cil) as cast:
            orez.to_file(cast)
    return cesta_a.Vstupy(
        gpd.read_file(cil).set_index("name").geometry,
        breh,
        zkouska.DATA / "GEBCO_2014_2D.nc",
        zkouska.DATA / "natura.tiff",
        zkouska.lode_vyrez() if lode else None,
    )


def body(v, breh, zeme, more_km2, lode):
    return cesta_b.body(
        v.more.loc[zeme], breh, v.gebco, v.natura, v.lode if lode else None,
        krok=cesta_b.KROK / (5 if more_km2 < MALE_MORE_KM2 else 1),
    )  # fmt: skip


def slozka():
    s = zkouska.MEZI / "evropa"
    s.mkdir(parents=True, exist_ok=True)
    return s


def otisk_kodu() -> str:
    jmena = "cesta_a.py cesta_b.py tvary.py zaver.py pricina.py zkouska.py evropa.py uv.lock"
    zdroj = b"".join(Path(__file__).with_name(j).read_bytes() for j in jmena.split())
    return hashlib.sha256(zdroj).hexdigest()


# kód, který tento proces opravdu používá; soubory se později mohou změnit
KOD_PRI_STARTU = otisk_kodu()


class Zmena(zkouska.Stop):
    """Kód nebo vstupy se změnily za běhu: zastaví všechny země, ne jen jednu."""


class Beh:
    """Otisk kódu a vstupů vzatý jednou při startu. Patří do názvu všeho uloženého."""

    def __init__(self):
        self.vstupy = self._stav_vstupu()
        sha = [s["sha256"] for s in zkouska.over_otisky().values()]
        self.otisk = hashlib.sha256("".join([KOD_PRI_STARTU, *sha]).encode()).hexdigest()[:10]
        self.over()

    @staticmethod
    def _stav_vstupu():
        stavy = [(zkouska.DATA / j).stat() for j in zkouska.OTISKY if (zkouska.DATA / j).exists()]
        return [(s.st_size, s.st_mtime_ns) for s in stavy]

    def over(self):
        """Volá se před každým uložením i před souhrnem."""
        if otisk_kodu() != KOD_PRI_STARTU:
            raise Zmena("za běhu se změnil kód, spusť výpočet znovu")
        if self._stav_vstupu() != self.vstupy:
            raise Zmena("za běhu se změnil vstupní soubor, spusť výpočet znovu")


def bunky(beh, v, zeme, lem):
    """Čtverce s lodní vrstvou, uložené na disk."""
    cil = slozka() / f"bunky_{zeme}_{'lem' if lem else 'bez_lemu'}_{beh.otisk}.npz"
    if not cil.exists():
        q = cesta_a.bunky(v, zeme, lode=True, lem=lem)
        beh.over()
        with zkouska.nove(cil) as cast:
            np.savez_compressed(cast, **q)
    return dict(np.load(cil))


def pokryti(q, r) -> dict:
    ok = np.isfinite(r)
    return {
        n: 100 * km2[ok].sum() / km2.sum()
        for n, km2 in (("moře", q["more"]), ("W", q["w"].sum(0)))
    }


def nuly(q, em) -> float:
    """Nejvyšší podíl nul EMODnetu ve W mezi roky, %."""
    w = q["w"].sum(0)
    return max(
        100 * w[cesta_a.rusnost([c], q["x"], q["y"]) == 0].sum() / w.sum() for c in em
    )


def pevnina(p) -> float:
    """Podíl W, kde mapa hloubek ukazuje pevninu, %. Ponecháno jako v modelu."""
    w = p["km2"] * p["w"].any(0)
    return 100 * w[p["pevnina"]].sum() / w.sum()


def kontrola_zeme(beh, v, breh, em, z) -> dict:
    q = cesta_a.bunky(v, z, lode=False)
    bez = cesta_a.bunky(v, z, lode=False, lem=False)
    p = body(v, breh, z, q["more"].sum(), lode=False)
    r = cesta_a.rusnost(em, q["x"], q["y"])
    return dict(
        more_km2=q["more"].sum(),
        W_km2=q["w"].sum(),
        pokryti_proc=pokryti(q, r),
        EMODnet_nuly_ve_W_proc=nuly(q, em),
        pevnina_ve_W_proc=pevnina(p),
        W_rozdil_cest_proc=zkouska.over_cesty(z, bez, p, "W")["W"],
        lem_proc_W=100 * (q["w"].sum() / bez["w"].sum() - 1),
    )


def dopad_zeme(beh, v, breh, em, z) -> dict:
    q = bunky(beh, v, z, lem=True)
    p = body(v, breh, z, q["more"].sum(), lode=True)
    rozdil = zkouska.over_cesty(z, bunky(beh, v, z, lem=False), p, "WA")
    c = pokryti(q, cesta_a.rusnost(em, q["x"], q["y"]))
    W, A = q["w"].sum(), q["a"].sum()
    stredy = gpd.GeoSeries(
        gpd.points_from_xy(q["x"] * 1000 + 500, q["y"] * 1000 + 500), crs=3035
    ).to_crs(4326)
    jih = stredy.y.to_numpy() < 36
    out = dict(
        W_cele_km2=W,
        A_cele_km2=A,
        W_jih_36_km2=q["w"][:, jih].sum(),
        A_jih_36_km2=q["a"][:, jih].sum(),
        pokryti_proc=c,
        EMODnet_nuly_ve_W_proc=nuly(q, em),
        pevnina_ve_W_proc=pevnina(p),
        rozdil_cest_proc_W=rozdil,
    )
    if min(c.values()) < MIN_POKRYTI:
        text = "Jen L: EMODnet pokrývá pod 90 % moře."
        return out | dict(závěr=dict(zaver=text), hlavní=None)
    out |= zkouska.vysledek_zeme(v, z, q, p, em)
    if W < MIN_W_KM2:
        out["závěr"] = dict(zaver="Verdikt se nedává: posuzované moře pod 500 km².")
    return out


def rozloz(o: dict) -> np.ndarray:
    """(W1, W0, A1, A0, C1, C0) v km²: rušné a klidné W, vyřazené a kontrola.

    Vyjde z L, podílu rušného moře, H − F a přínosu, které dávají obě cesty.
    """
    W, A = o["W_km2"], o["L_proc"] * o["W_km2"] / 100
    W1 = W * o["rusne_proc_W"] / 100

    def rozdel(hf):
        if hf is None:  # celé moře je jen rušné, nebo jen klidné
            return (A, 0) if W1 else (0, A)
        F = (A - hf * W1) / W
        return A - F * (W - W1), F * (W - W1)

    bez = None if o["HF"] is None else o["HF"] - o["prinos"]
    return np.array([W1, W - W1, *rozdel(o["HF"]), *rozdel(bez)])


def soucet(polozky: list[dict]) -> dict:
    """Totéž co u země pro více zemí dohromady; kontrola má díl každé země zvlášť."""
    W1, W0, A1, A0, C1, C0 = sum(rozloz(o) for o in polozky)
    W, A = W1 + W0, A1 + A0
    out = dict(
        W_km2=W,
        A_km2=A,
        L_proc=100 * A / W,
        rusne_proc_W=100 * W1 / W,
        klidne_vyloucene_km2=A0,
        rusne_propustene_km2=W1 - A1,
        klidne_proc_A=100 * A0 / A if A else None,
        klidne_proc_W=100 * W0 / W,
        H=A1 / W1 if W1 else None,
        F=A0 / W0 if W0 else None,
        HF=None,
        prinos=None,
    )
    if W1 and W0:
        out["HF"] = A1 / W1 - A0 / W0
        out["prinos"] = out["HF"] - (C1 / W1 - C0 / W0)
    return out


def celkem(polozky: list[dict]) -> dict:
    """Součet ploch, ale H − F a přínos jako vážený průměr uvnitř zemí.

    Váha země je rušné W × klidné W / W. Ze sečtených ploch by se do H − F
    vešel i rozdíl mezi zeměmi; takové číslo zůstává jen jako popis.
    """
    s = soucet(polozky)
    popis = dict(HF_ze_souctu_popis=s["HF"], prinos_ze_souctu_popis=s["prinos"])
    uvnitr = [o for o in polozky if o["HF"] is not None]
    s |= dict(HF=None, prinos=None)
    if uvnitr:
        vahy = [
            o["W_km2"] * o["rusne_proc_W"] * (100 - o["rusne_proc_W"]) for o in uvnitr
        ]
        s |= {n: np.average([o[n] for o in uvnitr], weights=vahy) for n in ("HF", "prinos")}
    return s | popis


def verdikt(o: dict) -> str | None:
    if o["L_proc"] >= 3 and o["HF"] is None:
        return None
    return zaver.verdikt(o["L_proc"], o)


def celek(zeme: dict[str, dict]) -> dict:
    """Souhrn; hlavní L je z celého W, zbytek jen z moře s hodnotou EMODnetu."""
    W, A = (sum(s[n] for s in zeme.values()) for n in ("W_cele_km2", "A_cele_km2"))
    jw, ja = (sum(s[n] for s in zeme.values()) for n in ("W_jih_36_km2", "A_jih_36_km2"))
    s_emodnetem = [s for s in zeme.values() if s["hlavní"]]
    out = dict(
        zemi=len(zeme),
        W_km2=W,
        A_km2=A,
        L_proc=100 * A / W,
        A_GW=A * cesta_a.MW_NA_KM2 / 1000,
        L_jizne_od_36_proc=100 * ja / jw if jw else None,
        L_severne_od_36_proc=100 * (A - ja) / (W - jw),
        závěry_zemí=dict(Counter(s["závěr"]["zaver"] for s in zeme.values())),
        jen_L=[z for z, s in zeme.items() if not s["hlavní"]],
    )
    if not s_emodnetem:
        return out
    hlavni = celkem([s["hlavní"] for s in s_emodnetem])
    varianty = {
        n: celkem([s["varianty"][n] for s in s_emodnetem])
        for n in s_emodnetem[0]["varianty"]
    }
    return out | dict(
        závěr=zaver.zaver_celku(
            verdikt(hlavni),
            {n: verdikt(x) for n, x in varianty.items()},
            {
                z: (s["závěr"].get("hlavni"), s["hlavní"]["W_km2"])
                for z, s in zeme.items()
                if s["hlavní"]
            },
        ),
        země_se_záporným_HF={
            z: s["hlavní"]["HF"]
            for z, s in zeme.items()
            if s["hlavní"] and (s["hlavní"]["HF"] or 0) < 0
        },
        hlavní=hlavni,
        varianty=varianty,
    )


def over_zname(zeme: dict[str, dict], zname: dict[str, dict]):
    """Dánsko a Řecko musí vyjít stejně jako ve zveřejněné zkoušce."""
    for z, ceka in zname.items():
        ma = zeme[z]["hlavní"]
        for n in ("L_proc", "H", "F", "HF", "prinos"):
            if not abs(ma[n] - ceka["hlavní"][n]) <= 1e-6:
                raise zkouska.Stop(f"{z}: {n} je {ma[n]}, ve zkoušce {ceka['hlavní'][n]}")


def po_zemich(nazev, funkce, beh, *vstup) -> dict:
    """Spočítá země jednu po druhé a každou hned uloží.

    Země, u které neplatí podmínka zastavení, se neuloží; ostatní se dopočítají,
    aby se při dalším běhu nemusely opakovat, ale souhrn nevznikne.
    """
    out, stop = {}, {}
    for z in ZEME:
        cil = slozka() / f"{nazev}_{z}_{beh.otisk}.json"
        if not cil.exists():
            t = time.time()
            try:
                vysl = funkce(beh, *vstup, z)
            except Zmena:
                raise
            except zkouska.Stop as duvod:
                stop[z] = str(duvod)
                print(f"# {z}: STOP", flush=True)
                continue
            vysl["cas_s"] = round(time.time() - t, 1)
            vysl["pamet_nejvyse_GB"] = round(
                resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 1
            )
            beh.over()
            with zkouska.nove(cil) as cast:
                cast.write_text(json.dumps(vysl, ensure_ascii=False, default=float))
        out[z] = json.loads(cil.read_text())
        print(f"# {z}: hotovo za {out[z]['cas_s']} s", flush=True)
    beh.over()
    if stop:
        raise zkouska.Stop("; ".join(stop.values()))
    return out


def tabulka(zeme: dict[str, dict]) -> str:
    def c(x, n=1):
        return "–" if x is None else f"{x:,.{n}f}".replace(",", " ").replace(".", ",")

    radky = [
        "| Země | Posuzované moře km² | Vyřazeno km² | L % | Klidné z vyřazeného % "
        "| H | F | H − F | Přínos | Nuly EMODnetu % | Pevnina % | Závěr |",
        "|---|" + "---:|" * 10 + "---|",
    ]
    for z, s in sorted(zeme.items(), key=lambda p: -p[1]["A_cele_km2"]):
        W, A, h = s["W_cele_km2"], s["A_cele_km2"], s["hlavní"] or {}
        klid = soucet([h])["klidne_proc_A"] if h else None
        cisla = [c(W, 0), c(A, 0), c(100 * A / W), c(klid)]
        cisla += [c(h.get(n), 3) for n in ("H", "F", "HF", "prinos")]
        cisla += [c(s["EMODnet_nuly_ve_W_proc"]), c(s["pevnina_ve_W_proc"])]
        radky.append(f"| {z} | {' | '.join(cisla)} | {s['závěr']['zaver']} |")
    return "\n".join(radky)


def priprav(lode):
    beh = Beh()
    _, h = zkouska.ropa()
    zkouska.over_ropu(h)
    v = vstupy(lode)
    return beh, v, v.breh.to_crs(3035).union_all(), zkouska.emodnet()


def kontrola() -> dict:
    zeme = po_zemich("kontrola", kontrola_zeme, *priprav(lode=False))
    return {"země": zeme, "čas_celkem_s": sum(s["cas_s"] for s in zeme.values())}


def dopad() -> dict:
    zname = json.loads((zkouska.TADY / "vysledek.json").read_text())["země"]
    zeme = po_zemich("dopad", dopad_zeme, *priprav(lode=True))
    over_zname(zeme, zname)
    nove = {z: s for z, s in zeme.items() if z not in zname}
    print(tabulka(zeme))
    return {"celek": celek(zeme), "celek bez DK a GR": celek(nove), "země": zeme}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("co", choices=["kontrola", "dopad"])
    p.add_argument("--povolit-dopad", action="store_true")
    a = p.parse_args(argv)
    if a.co == "dopad" and not a.povolit_dopad:
        raise SystemExit("Dopad se počítá až na pokyn: přidej --povolit-dopad.")
    soubor = "kontrola_evropa.json" if a.co == "kontrola" else "vysledek_evropa.json"
    (zkouska.TADY / soubor).unlink(missing_ok=True)
    try:
        vysl = kontrola() if a.co == "kontrola" else dopad()
    except zkouska.Stop as duvod:
        zkouska.zapis(soubor, {"STOP": str(duvod)})
        raise SystemExit(f"STOP: {duvod}")
    zkouska.zapis(soubor, vysl)


if __name__ == "__main__":
    main()
