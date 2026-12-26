"""Zkoušky na umělých datech se známou odpovědí: uv run pytest -q kod"""
import hashlib
import itertools
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import polars as pl
import pytest

import data as dt
import jadro as j
import priprava
from beh import kroky, nanecisto, spust
from priprava import hral, priprav

KOD = Path(__file__).parent
HLAVA = dt.SLOUPCE + ["winner_name", "loser_name"]
KOLA32 = ["R32", "R16", "QF", "SF", "F"]


def sehraj(rng, hraci, talent, tid, datum, ztrata_nasazenych=False):
    """Turnaj 32 hráčů: nasazených 8 po jednom do čtveřic, ostatní losem. Vrátí řádky archivu a počty výher."""
    por = np.argsort(-talent)
    mista = np.full(32, -1)
    mista[np.arange(8) * 4 + rng.integers(0, 4, 8)] = rng.permutation(por[:8])
    mista[mista < 0] = rng.permutation(por[8:])
    nas = {p: i + 1 for i, p in enumerate(por[:8])}
    if ztrata_nasazenych:
        nas = {p: s for p, s in nas.items() if s > 4}
    vek = np.round(rng.uniform(16, 24, 32), 1)
    poradi = [int(q) if q > 300 else "" for q in rng.integers(1, 1500, 32)]
    vstup = ["" if p in por[:8] else rng.choice(["", "", "Q", "WC"]) for p in range(32)]
    radky, vyhry, x, c = [], np.zeros(32), mista, 0
    for kolo in KOLA32:
        dal = []
        for a, b in x.reshape(-1, 2):
            if rng.random() > 1 / (1 + np.exp(-(talent[a] - talent[b]))):
                a, b = b, a
            c += 1
            vyhry[a] += 1
            dal.append(a)
            r = {"tourney_id": tid, "tourney_date": datum, "match_num": c, "score": "6-0 6-0", "round": kolo, "winner_name": "TAJNE JMENO", "loser_name": "TAJNE JMENO"}
            for s, p in (("winner", a), ("loser", b)):
                r |= {f"{s}_id": hraci[p], f"{s}_seed": nas.get(p, ""), f"{s}_entry": vstup[p], f"{s}_age": vek[p], f"{s}_rank": poradi[p]}
            radky.append(r)
        x = np.array(dal)
    return radky, vyhry


def archiv(koren: Path, ucinek: float, seme: int = 1, skupin: int = 220, vada: bool = False) -> None:
    """Skupiny 32 hráčů hrají spolu 6 turnajů; v pátém roce hraje ten, komu to dá náhoda a `ucinek` za každou výhru navíc."""
    rng = np.random.default_rng(seme)
    S = koren / "data/surova"
    S.mkdir(parents=True)
    (koren / "vysledky").mkdir()
    for sex in ("atp", "wta"):
        radky, zbyli = [], []
        for g in range(skupin // 2):
            hraci, talent, celkem = 1000 + 32 * g + np.arange(32), rng.normal(0, 0.5, 32), np.zeros(32)
            for k in range(6):
                r, w = sehraj(rng, hraci, talent, f"2010-{g}-{k}", 20100104 + 7 * k if k < 4 else 20100201 + 7 * (k - 4), vada)
                radky += r
                celkem += w
            hraje = rng.random(32) < np.clip(0.4 + ucinek * (celkem - 6 * 31 / 32), 0, 1)
            zbyli += list(hraci[hraje])
        zbyli = rng.permutation(zbyli)
        for q in range(0, len(zbyli) - 31, 32):  # turnaj v pátém roce
            radky += sehraj(rng, zbyli[q: q + 32], np.zeros(32), f"2014-{q}", 20140630)[0]
        pl.DataFrame(radky, schema=HLAVA, infer_schema_length=None, strict=False).write_csv(S / f"{sex}_matches_2010.csv")
        pl.DataFrame({"ranking_date": ["20140630"] * 300, "rank": range(1, 301), "player": range(1000, 1300)}).write_csv(S / f"{sex}_rankings_10s.csv")
    (koren / "soucty.sha256").write_text("".join(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}\n" for f in sorted(S.glob("*.csv"))))


@pytest.fixture(scope="module")
def s_ucinkem(tmp_path_factory):
    k = tmp_path_factory.mktemp("ucinek")
    archiv(k, 0.06)
    return priprav(k, 400)


def test_pavouk_proti_vyctu():
    rng = np.random.default_rng(2)
    P = j.sance(rng.normal(1500, 200, 8), rng.integers(0, 40, 8).astype(float))
    assert np.allclose(P + P.T, 1)
    prvni, celkem = j.projdi(P, np.array([np.arange(8), [3, 1, 2, 0, 7, 5, 6, 4]]))
    for r, x in enumerate(([0, 1, 2, 3, 4, 5, 6, 7], [3, 1, 2, 0, 7, 5, 6, 4])):
        cekano = np.zeros(8)
        for vys in itertools.product((0, 1), repeat=7):  # všech 128 průběhů turnaje
            p, hraci, it, w = 1.0, list(x), iter(vys), np.zeros(8)
            while len(hraci) > 1:
                dal = []
                for a, b in zip(hraci[::2], hraci[1::2]):
                    a, b = (a, b) if next(it) else (b, a)
                    p *= P[a, b]
                    w[a] += 1
                    dal.append(a)
                hraci = dal
            cekano += p * w
        assert np.allclose(celkem[r], cekano)
        assert np.isclose(prvni[r][x[0]], P[x[0], x[1]])


def test_nove_losy_drzi_nasazene_a_prumer_sedi():
    rng = np.random.default_rng(3)
    elo, n, nas = rng.normal(1500, 150, 32), rng.integers(0, 30, 32).astype(float), np.arange(32) % 4 == 1
    prvni, celkem, _ = j.losy_turnaje(elo, n, nas, "x", 40000)
    assert np.abs(prvni[1:, ~nas].mean(0)).max() < 0.006  # přesný průměr = průměr losů
    assert np.abs(celkem[1:].mean(0)).max() < 1e-9
    a, b = (j.losy_turnaje(elo, n, nas, k, 5)[1] for k in ("x", "x"))
    assert (a == b).all() and not np.allclose(a, j.losy_turnaje(elo, n, nas, "y", 5)[1])


def test_slozeni_pavouka():
    r, _ = sehraj(np.random.default_rng(4), np.arange(32), np.zeros(32), "t", 20100104)
    z = [(a["winner_id"], a["loser_id"], float(dt.KOLA[a["round"]])) for a in r]
    s = dt.slozit(z)
    assert sorted(s) == list(range(32)) and {frozenset(s[i: i + 2]) for i in range(0, 32, 2)} == {frozenset(q[:2]) for q in z if q[2] == 8}
    assert dt.slozit(z[:-1]) is None
    assert dt.slozit(z[:16] + [(z[0][1], *z[16][1:])] + z[17:]) is None  # postoupil poražený


def test_elo_jen_z_drivejsich_turnaju(s_ucinkem):
    d = dt.nacti_zapasy(s_ucinkem["koren"] / "data/surova")
    a = dt.pridej_elo(d)
    den = a["day"].unique().sort()[2]
    b = dt.pridej_elo(d.with_columns(kontumace=pl.when(pl.col("day") >= den).then(True).otherwise("kontumace")))
    q = ["winner_elo", "winner_n", "loser_elo", "loser_n"]
    assert a.filter(pl.col("day") <= den).select(q).equals(b.filter(pl.col("day") <= den).select(q))
    assert a.filter(pl.col("day") == a["day"].min()).select(pl.col("winner_elo").eq(1500).all()).item()


def test_zapas_ve_dvou_souborech_jen_jednou(tmp_path):
    archiv(tmp_path / "x", 0.0, 8, 4)
    S = tmp_path / "x/data/surova"
    a = dt.nacti_zapasy(S)
    (S / "wta_matches_qual_itf_2010.csv").write_bytes((S / "wta_matches_2010.csv").read_bytes())
    assert dt.nacti_zapasy(S).equals(a)


def test_okna_let():
    v = pl.DataFrame({"pid": [7] * 1, "day": [1000]})
    for posun, rok in ((-366, None), (-365, 0), (-1, 0), (0, None), (1, 1), (365, 1), (366, 2), (1095, 3), (1096, 4), (1461, 4), (1462, 5), (1826, 5), (1827, None)):
        vst = {"v": v, "ucasti": pl.DataFrame({"pid": [6, 7, 8], "day": [2500, 1000 + posun, 2500]})}
        assert [r for r in range(6) if hral(vst, r)[0]] == ([] if rok is None else [rok]), posun


def test_deset_turnaju_a_nahradnici(s_ucinkem):
    v = s_ucinkem["v"]
    assert v["k"].max() <= 10 and v["seed"].null_count() == len(v)
    assert v.filter(pl.col("day") < dt.den("2011-01-01")).height == 220 * 6 * 24
    pole = pl.read_parquet(s_ucinkem["koren"] / "data/pole.parquet")
    p, _ = dt.vyber(pole.drop("k", "prvni", "v", "nahradnik", "s_nahradnikem").with_columns(entry=pl.when(pl.col("pid") == v["pid"][0]).then(pl.lit("LL")).otherwise("entry")), s_ucinkem["ucasti"])
    assert v["pid"][0] not in p.filter("v")["pid"]


@pytest.mark.parametrize("od,do,vysledek", [
    (0.03, 0.05, "šťastný los pomáhá"), (0.001, 0.027, "šťastný los pomáhá"), (0.001, 0.02, "šťastný los pomáhá"), (-0.02, -0.001, "šťastný los škodí"),
    (-0.05, -0.03, "šťastný los škodí"), (-0.012, 0.014, "velký účinek vylučujeme"), (-0.001, 0.026, "nevíme"), (-0.026, 0.001, "nevíme"), (-0.03, 0.03, "nevíme")])
def test_pravidla(od, do, vysledek):
    assert j.zaver({"od": od, "do": do}) == vysledek
    assert j.zaver({"od": od, "do": do}, {"od99": 0.001, "do99": 0.01}) == "neplatí"
    dobra = {"od99": -0.001, "do99": 0.01}
    assert j.zaver({"od": od, "do": do}, dobra) == vysledek
    v = j.veta({"číslo": (od + do) / 2, "od": od, "do": do}, dobra, 0.068)
    assert f"{100 * abs(do):.2f}".replace(".", ",") in v and "smaže" not in v
    assert ("nepoznala" in v) == (vysledek == "velký účinek vylučujeme") and ("i malý" in v) == ("los" in vysledek and min(abs(od), abs(do)) < 0.025)


def test_najde_ucinek_a_nanecisto_ne(s_ucinkem, tmp_path):
    z = spust(s_ucinkem, tmp_path / "a")
    h = z["hlavní"]
    assert h["od"] > 0 and h["od99"] < 0.06 < h["do99"] and z["závěr"]["závěr"] == "šťastný los pomáhá" and "zvyšuje" in z["závěr"]["věta"]
    assert abs(h["chyba"] / h["chyba po hráčích"] - 1) < 0.2
    assert abs(kroky(nanecisto(s_ucinkem))["hlavní"]()["číslo"]) < 3 * h["chyba"]
    assert "TAJNE" not in "".join(f.read_text() for f in (tmp_path / "a").iterdir())


def test_plany_poplach(tmp_path):
    mimo = 0
    for s in range(12):
        archiv(tmp_path / str(s), 0.0, 100 + s, 60)
        h = kroky(priprav(tmp_path / str(s), 300))["hlavní"]()
        mimo += not h["od"] <= 0 <= h["do"]
    assert mimo <= 3


def test_vadni_nasazeni_a_brana(tmp_path, s_ucinkem):
    archiv(tmp_path / "vada", 0.0, 5, 20, vada=True)
    d = dt.pridej_elo(dt.nacti_zapasy(tmp_path / "vada/data/surova"))
    with pytest.raises(ValueError, match="empty"):  # nezbyde jediný pavouk
        dt.pavouky(d.filter(pl.col("day") < dt.den("2011-01-01")))
    posunute = s_ucinkem | {"skut": {k: x + 0.05 for k, x in s_ucinkem["skut"].items()}}
    with pytest.raises(SystemExit, match="průměrné štěstí"):
        spust(posunute, tmp_path / "o")
    assert [f.name for f in (tmp_path / "o").iterdir()] == ["brana.json"]


def test_zmenena_data_zastavi(tmp_path):
    archiv(tmp_path / "z", 0.0, 6, 5)
    f = tmp_path / "z/data/surova/atp_matches_2010.csv"
    f.write_text(f.read_text().replace("6-0 6-0", "6-1 6-0", 1))
    with pytest.raises(SystemExit, match="liší"):
        priprav(tmp_path / "z", 10)


def test_preruseni(tmp_path):
    """Násilně ukončený běh po navázání dá do písmene stejné výsledky."""
    for k in ("cely", "preruseny"):
        archiv(tmp_path / k, 0.03, 7, 120)
    prog = "import sys; from pathlib import Path; from priprava import priprav; from beh import spust; k=Path(sys.argv[1]); spust(priprav(k, 3000, 60), k/'vysledky/ostry')"
    def pust(k):
        return subprocess.Popen([sys.executable, "-c", prog, str(tmp_path / k)], cwd=KOD)
    assert pust("cely").wait() == 0
    zabito = 0
    for cekat in (1.5, 2.5, 3.5, 4.5, 5.5, 6.5):
        p = pust("preruseny")
        time.sleep(cekat)
        if p.poll() is None:
            os.kill(p.pid, signal.SIGKILL)
            zabito += 1
        p.wait()
    assert pust("preruseny").wait() == 0 and zabito >= 2
    a, b = ({f.name: json.loads(f.read_text()) for f in (tmp_path / k / "vysledky/ostry").glob("*.json")} for k in ("cely", "preruseny"))
    assert a == b and len(a) == len(kroky(priprav(tmp_path / "cely", 3000))) + 2


def test_druhy_program_na_umelych_datech(s_ucinkem):
    from zkouska import shoda
    subprocess.run([sys.executable, KOD / "druhy.py", s_ucinkem["koren"] / "data"], check=True)
    s = shoda(s_ucinkem)
    assert s["jen v jednom"] == 0 and s["podíl rozdílu nad 0,01"] == 0 and s["celý pavouk: korelace"] > 0.99
