"""Umělé zkoušky výpočtu pro více zemí. Spuštění: uv run pytest -q

Svět se dvěma zeměmi je z test_zkouska.py; tady jde o součet, navázání po
přerušení, zastavení a okrajové země.
"""

import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

import cesta_a
import cesta_b
import evropa
import pricina
import zaver
import zkouska
from test_zkouska import RUSNY_SEVER, _emodnet, _lode, _nahodne, _obe_cesty, svet  # noqa: F401


def _polozka(b, prah=3):
    return dict(W_km2=b["w"].sum(), L_proc=100 * b["a"].sum() / b["w"].sum()) | (
        cesta_a.rozliseni(*(b[n] for n in "wanr"), prah)
    )


def test_soucet_se_rovna_primemu_vypoctu():
    rng = np.random.default_rng(1)
    zeme = []
    for dil in (0.1, 0.5, 0.9):
        w = rng.random(500)
        n = w * rng.random(500)
        zeme.append(dict(w=w, n=n, a=n * dil * rng.random(500), r=rng.random(500) * 6))
    zeme.append(dict(w=np.ones(5), n=np.ones(5), a=np.full(5, 0.3), r=np.full(5, 9.0)))
    zeme.append(dict(w=np.ones(5), n=np.zeros(5), a=np.zeros(5), r=np.arange(5.0)))
    s = evropa.soucet([_polozka(b) for b in zeme])
    w, a, r = (np.concatenate([b[n] for b in zeme]) for n in "war")
    kontrola = np.concatenate(
        [b["n"] * (b["a"].sum() / b["n"].sum() if b["n"].any() else 0) for b in zeme]
    )
    R = r >= 3

    def hf(x):
        return x[R].sum() / w[R].sum() - x[~R].sum() / w[~R].sum()

    assert s["L_proc"] == pytest.approx(100 * a.sum() / w.sum())
    assert s["klidne_proc_A"] == pytest.approx(100 * a[~R].sum() / a.sum())
    assert s["HF"] == pytest.approx(hf(a))
    assert s["prinos"] == pytest.approx(hf(a) - hf(kontrola))
    # jedna země: souhrn vrátí její vlastní čísla
    jedna = _polozka(zeme[0])
    for n in ("L_proc", "H", "F", "HF", "prinos", "klidne_vyloucene_km2"):
        assert evropa.soucet([jedna])[n] == pytest.approx(jedna[n])


def _zeme(rusnych, H, F, W=10_000.0, nenulova=1.0):
    """Hotová země pro souhrn: `rusnych` je podíl rušného moře, H a F jsou dané."""
    w = np.array([rusnych, 1 - rusnych]) * W
    a = w * [H, F]
    o = _polozka(dict(w=w, n=w * nenulova, a=a, r=np.array([9.0, 0.0])))
    v = zaver.verdikt(o["L_proc"], o)
    return dict(
        W_cele_km2=W, A_cele_km2=a.sum(), W_jih_36_km2=0, A_jih_36_km2=0,
        hlavní=o, varianty={"cesta B": o}, závěr=zaver.zaver(v, {}),
    )  # fmt: skip


@pytest.mark.parametrize(
    "x, y, ceka",
    [
        # v obou zemích H = F: rušnější země má jen vyšší L
        ((0.8, 0.8, 0.8), (0.2, 0.2, 0.2), zaver.NEROZLISI),
        # v obou zemích se rušné moře vyřazuje méně než klidné
        ((0.85, 0.7, 0.8), (0.15, 0.1, 0.2), zaver.NEROZLISI),
        # v obou zemích H − F = 0,3, ale klidnější země má vyšší L
        ((0.8, 0.35, 0.05), (0.2, 0.95, 0.65), zaver.SLEDUJE),
        # 0,75 a −0,15: průměr 0,3 nepopisuje ani jednu zemi
        ((0.5, 0.85, 0.1), (0.5, 0.35, 0.5), zaver.LISI),
    ],
)
def test_celek_nezakryje_co_plati_v_zemich(x, y, ceka):
    v = evropa.celek({"X": _zeme(*x), "Y": _zeme(*y)})
    assert v["závěr"]["zaver"] == ceka
    prumer = ((x[1] - x[2]) + (y[1] - y[2])) / 2  # váhy jsou v páru stejné
    assert v["hlavní"]["HF"] == pytest.approx(prumer)
    zaporne = {z for z, (_, H, F) in dict(X=x, Y=y).items() if H < F - 1e-9}
    vypsane = {z for z, hf in v["země_se_záporným_HF"].items() if hf < -1e-9}
    assert vypsane == zaporne


def test_vaha_zeme_a_jedna_zeme():
    a, b = _zeme(0.5, 0.9, 0.3, W=1000), _zeme(0.1, 0.5, 0.4, W=5000)
    # váhy 0,25 × 1 000 a 0,09 × 5 000
    ceka = (250 * 0.6 + 450 * 0.1) / 700
    assert evropa.celek({"a": a, "b": b})["hlavní"]["HF"] == pytest.approx(ceka)
    v = evropa.celek({"a": a})
    assert v["závěr"]["zaver"] == a["závěr"]["zaver"]
    for n in ("L_proc", "HF", "prinos"):
        assert v["hlavní"][n] == pytest.approx(a["hlavní"][n])


@pytest.mark.parametrize("W, ceka", [(2499, zaver.SLEDUJE), (2501, zaver.LISI)])
def test_mez_shody_zemi(W, ceka):
    # Z se od průměru liší a má těsně pod, nebo těsně nad 25 % posuzovaného moře
    v = evropa.celek(
        {"A": _zeme(0.5, 0.9, 0.2, W=10_000 - W), "Z": _zeme(0.05, 0.5, 0.5, W=W)}
    )
    assert v["závěr"]["hlavni"] == zaver.SLEDUJE and v["závěr"]["zaver"] == ceka
    assert v["závěr"]["pevny"] == (ceka != zaver.LISI)
    assert v["závěr"]["zeme_s_jinym_verdiktem"] == {"Z": zaver.NEROZLISI}


def test_zeme_bez_verdiktu_do_shody_nepatri():
    male = _zeme(0.5, 0.5, 0.5, W=9000) | dict(závěr=dict(zaver="bez verdiktu"))
    v = evropa.celek({"A": _zeme(0.5, 0.95, 0.2, W=9000), "M": male})
    assert v["závěr"]["shoda_zemi_proc_W"] == 100


def test_celek_kdyz_je_kazda_zeme_jen_rusna_nebo_jen_klidna():
    v = evropa.celek({"A": _zeme(1.0, 0.5, 0), "B": _zeme(0.0, 0, 0.5)})
    assert v["závěr"]["hlavni"] is None and "nedává" in v["závěr"]["zaver"]


def test_hustsi_sit_cesty_b_da_stejnou_plochu(svet):  # noqa: F811
    breh = svet.breh.union_all()
    a = [
        cesta_b.body(svet.more.loc["DK"], breh, svet.gebco, svet.natura, krok=k)
        for k in (0.005, 0.0025)
    ]
    km2 = [(p["km2"] * p["w"]).sum() for p in a]
    assert len(a[1]["x"]) == pytest.approx(4 * len(a[0]["x"]), rel=0.01)
    assert km2[0] == pytest.approx(km2[1], rel=0.005)


@pytest.fixture
def beh(svet, tmp_path, monkeypatch):  # noqa: F811
    data = tmp_path / "data"
    data.mkdir()
    (data / "vstup.zip").write_bytes(b"x")
    # vyloučeno je 50–80 km od jihu; v Dánsku je tam rušno, v Řecku klid
    _lode(svet, dict.fromkeys(("DK", "GR"), lambda u, v: (v > 50) & (v < 80)))
    em = _emodnet(
        svet,
        {
            "DK": lambda u, v: np.where((v > 50) & (v < 80), 20, 0.1),
            "GR": lambda u, v: np.where(v > 80, 20, 0.1),
        },
    )
    for modul, zmeny in {
        zkouska: dict(
            TADY=tmp_path,
            DATA=data,
            MEZI=data / "mezi",
            OTISKY={"vstup.zip": (None, hashlib.sha256(b"x").hexdigest())},
            ropa=lambda: (np.zeros(13), np.array(pricina.ZACATEK)),
            emodnet=lambda: [em] * 4,
        ),
        evropa: dict(ZEME=["DK", "GR"], vstupy=lambda lode: svet),
    }.items():
        for jmeno, h in zmeny.items():
            monkeypatch.setattr(modul, jmeno, h)
    znama = {"země": {}}
    (tmp_path / "vysledek.json").write_text(json.dumps(znama))

    def spust(co="dopad"):
        try:
            evropa.main([co, "--povolit-dopad"])
        except SystemExit as e:
            assert str(e).startswith("STOP")
        soubor = "vysledek_evropa.json" if co == "dopad" else "kontrola_evropa.json"
        return json.loads((tmp_path / soubor).read_text())

    return spust


def test_celek_na_umelem_svete(beh):
    # Každá země: W 7 200, A 30 × 80 = 2 400. Rušné W je 2 400 a 20 × 80 = 1 600.
    v = beh()["celek"]
    assert v["L_proc"] == pytest.approx(33.3, abs=0.7)
    h = v["hlavní"]
    assert h["klidne_proc_A"] == pytest.approx(50, abs=1.5)
    assert h["klidne_proc_W"] == pytest.approx(100 * 10400 / 14400, abs=0.7)
    assert h["H"] == pytest.approx(0.6, abs=0.02)
    assert h["F"] == pytest.approx(2400 / 10400, abs=0.02)
    # uvnitř zemí: Dánsko 1, Řecko −2 400 / 5 600; váhy 1 600 a 1 244
    prumer = (1600 * 1 - 1244 * 2400 / 5600) / 2844
    assert h["HF"] == pytest.approx(prumer, abs=0.02)
    assert v["varianty"]["cesta B"]["HF"] == pytest.approx(h["HF"], abs=0.02)
    assert v["závěr"]["zaver"] == zaver.LISI
    assert list(v["země_se_záporným_HF"]) == ["GR"]
    assert v["závěry_zemí"] == {zaver.SLEDUJE: 1, zaver.NEROZLISI: 1}
    # Řecko umělého světa protíná 36. rovnoběžku, vyloučený pruh leží na severu
    assert v["L_jizne_od_36_proc"] < v["L_severne_od_36_proc"]


def test_po_preruseni_se_navaze(beh, monkeypatch):
    puvodni, volani = evropa.dopad_zeme, []

    def pocitadlo(*vstup):
        volani.append(vstup[-1])
        if volani == ["DK", "GR"]:
            raise KeyboardInterrupt
        return puvodni(*vstup)

    monkeypatch.setattr(evropa, "dopad_zeme", pocitadlo)
    with pytest.raises(KeyboardInterrupt):
        beh()
    assert not (zkouska.TADY / "vysledek_evropa.json").exists()
    v = beh()
    assert volani == ["DK", "GR", "GR"]
    assert set(v["země"]) == {"DK", "GR"}


def test_kod_zmeneny_za_behu_se_nesmisi(beh, tmp_path, monkeypatch):
    # Kód se upraví, zatímco se počítá Dánsko. Řecko spočítané starým kódem se nesmí
    # uložit jako nové, takže další běh musí spočítat obě země.
    kopie = tmp_path / "kod"
    kopie.mkdir()
    for f in Path(evropa.__file__).parent.glob("*.py"):
        (kopie / f.name).write_bytes(f.read_bytes())
    lock = Path(evropa.__file__).with_name("uv.lock").read_bytes()
    (kopie / "uv.lock").write_bytes(lock)
    monkeypatch.setattr(evropa, "__file__", str(kopie / "evropa.py"))
    puvodni, volani = evropa.dopad_zeme, []

    def uprava(*vstup):
        volani.append(vstup[-1])
        vysl = puvodni(*vstup)
        if volani == ["DK"]:
            with open(kopie / "cesta_a.py", "a") as f:
                f.write("# změna\n")
        return vysl

    monkeypatch.setattr(evropa, "dopad_zeme", uprava)
    prvni = beh()
    # nový proces by si otisk přečetl znovu
    monkeypatch.setattr(
        evropa, "KOD_PRI_STARTU", getattr(evropa, "otisk_kodu", str)(), raising=False
    )
    druhy = beh()
    assert volani == ["DK", "DK", "GR"]
    assert list(prvni) == ["STOP"] and "kód" in prvni["STOP"]
    assert "celek" in druhy


def test_vstup_zmeneny_za_behu_zastavi(beh, monkeypatch):
    puvodni = evropa.dopad_zeme

    def uprava(*vstup):
        vysl = puvodni(*vstup)
        (zkouska.DATA / "vstup.zip").write_bytes(b"jiny obsah")
        return vysl

    monkeypatch.setattr(evropa, "dopad_zeme", uprava)
    v = beh()
    assert list(v) == ["STOP"] and "vstupní soubor" in v["STOP"]
    assert not list(evropa.slozka().glob("dopad_*"))


@pytest.mark.parametrize("jmeno", ["pricina.py", "uv.lock", "cesta_b.py"])
def test_otisk_kodu_vidi_kazdy_soubor(tmp_path, monkeypatch, jmeno):
    zdroj = Path(evropa.__file__).parent
    for f in [*zdroj.glob("*.py"), zdroj / "uv.lock"]:
        (tmp_path / f.name).write_bytes(f.read_bytes())
    monkeypatch.setattr(evropa, "__file__", str(tmp_path / "evropa.py"))
    assert evropa.otisk_kodu() == evropa.KOD_PRI_STARTU
    (tmp_path / jmeno).write_bytes(b"jiny")
    assert evropa.otisk_kodu() != evropa.KOD_PRI_STARTU


def test_neshoda_v_jedne_zemi_zastavi_souhrn(beh, monkeypatch):
    puvodni = evropa.body

    def zmena(v, breh, z, km2, lode):
        p = puvodni(v, breh, z, km2, lode)
        return p | dict(nad=p["nad"] & (z != "DK"))

    with monkeypatch.context() as m:
        m.setattr(evropa, "body", zmena)
        v = beh()
        assert list(v) == ["STOP"] and "DK" in v["STOP"] and "GR" not in v["STOP"]
    assert "celek" in beh()  # po opravě se země bez verdiktu dopočítá


def test_jiny_vysledek_zname_zeme_zastavi(beh):
    h = beh()["země"]["GR"]["hlavní"]
    soubor = zkouska.TADY / "vysledek.json"
    soubor.write_text(json.dumps({"země": {"GR": {"hlavní": h}}}))
    assert "celek" in beh()
    soubor.write_text(json.dumps({"země": {"GR": {"hlavní": h | dict(H=h["H"] + 0.01)}}}))
    v = beh()
    assert list(v) == ["STOP"] and "GR" in v["STOP"]


def test_nizke_pokryti_a_male_more(beh, svet, monkeypatch):  # noqa: F811
    dira = {"DK": lambda u, v: np.where(v < 25, -9999, 5), "GR": lambda u, v: v}
    em = _emodnet(svet, dira, "dira.tif")
    monkeypatch.setattr(zkouska, "emodnet", lambda: [em] * 4)
    monkeypatch.setattr(evropa, "MIN_W_KM2", 1e6)
    v = beh()
    assert v["celek"]["jen_L"] == ["DK"]
    assert v["země"]["DK"]["hlavní"] is None
    assert "500 km²" in v["země"]["GR"]["závěr"]["zaver"]
    # do L celku patří obě země, do srovnání s EMODnetem jen Řecko
    assert v["celek"]["W_km2"] == pytest.approx(2 * v["celek"]["hlavní"]["W_km2"], rel=0.01)


def test_zeme_bez_zasahu(svet):  # noqa: F811
    a, b = _obe_cesty(svet, dict.fromkeys(("DK", "GR"), lambda u, v: v < -99), RUSNY_SEVER)
    o = _polozka(a["DK"])
    assert zaver.verdikt(o["L_proc"], o) == zaver.SKORO_NEMENI
    assert evropa.soucet([o])["klidne_proc_A"] is None
    assert cesta_b.rozliseni(b["DK"], 3)["prinos"] == 0


def test_soucet_bez_informace(svet):  # noqa: F811
    a, _ = _obe_cesty(svet, _nahodne((0.8, 0.3), (0.5, 0.5), 3), RUSNY_SEVER)
    s = evropa.celkem([_polozka(b) for b in a.values()])
    assert s["HF"] == pytest.approx(0.25, abs=0.02)
    assert evropa.verdikt(s) == zaver.JEN_LODE


def test_kontrola_bez_lodi(beh, monkeypatch):
    # kontrola nesmí lodní vrstvu ani otevřít
    monkeypatch.setattr(cesta_a, "pridej_lode", lambda *a, **k: pytest.fail("lodě"))
    v = beh("kontrola")
    for s in v["země"].values():
        assert s["W_km2"] == pytest.approx(7200, rel=0.02)
        assert abs(s["W_rozdil_cest_proc"]) < 1


def test_dopad_jen_s_povolenim():
    with pytest.raises(SystemExit):
        evropa.main(["dopad"])
