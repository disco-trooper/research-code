"""Zkoušky programu na umělých datech se známou odpovědí. Skutečné S se nepočítá.
nice -n 15 uv run --no-project --with numpy --with pandas python kod/test_ostry.py
"""
import json, os, pathlib, random, signal, subprocess, sys, tempfile, time
import numpy as np
import jadro as j, ostry as o, svety as sv, zkouska as z

rng = np.random.default_rng(5)
SADY = [s for s, _ in z.hlavni_sady()]
VZORY = [sv.Vzor(s, rng) for s in SADY]
PY, ZDE = sys.executable, pathlib.Path(__file__).resolve().parent


def pomalu(s, w=None, tri=False, konec=None, bez=None):
    """S jedné sady podle slov plánu, po jednotlivých dvojicích zemí a bez společných funkcí"""
    h = list(s.hranice)
    if konec: h[-1] = konec
    R = {r: i for i, r in enumerate(s.roky)}
    cena = lambda roky, g, i: sum(s.L[R[r], g, i] for r in roky) / len(roky)
    ob = []
    for q in range(len(h) - 1):
        a, b = h[q], h[q + 1]
        if tri:
            za = [a, a + 1, a + 2] if q == 0 else [a + 1, a + 2, a + 3]
            ko = [b - 2, b - 1, b] if q == len(h) - 2 else [b - 3, b - 2, b - 1]
        else:
            za, ko = [a], [b]
        ob.append((za, ko, sum(ko) / len(ko) - sum(za) / len(za)))
    G, I = s.L.shape[1:]
    T = {}
    for q, (za, ko, n) in enumerate(ob):
        for g in range(G):
            m = {i: 100 * (cena(ko, g, i) - cena(za, g, i)) / n for i in range(I) if s.L[0, g, i] == s.L[0, g, i]}
            pr = sum(m.values()) / len(m)
            for i in m: T[q, g, i] = m[i] - pr
    c = v = 0.
    for i in range(I):
        if s.skupiny[i] == bez: continue
        zeme = [g for g in range(G) if (0, g, i) in T]
        dv = [(a, b) for a in zeme for b in zeme if a != b]
        for q in range(len(ob) - 1):
            c += sum(T[q, a, i] * T[q + 1, b, i] for a, b in dv) / len(dv)
            v += sum(T[q, a, i] * T[q, b, i] for a, b in dv) / len(dv)
    return c / v


def test_druhy_vypocet():
    x, w = sv.svet(VZORY, "skutečné tvary", .5, rng), [.75, .25]
    for kw in ({}, {"tri": True}, {"konec": 2019}):
        a = j.odhad(x, w, **kw)
        assert np.allclose(a["S_sad"], [pomalu(s, **kw) for s in x], atol=1e-9), kw
    a = j.odhad(x, w)
    jm = sorted(set(x[0].skupiny) | set(x[1].skupiny))
    J = np.array([.75 * pomalu(x[0], bez=g) + .25 * pomalu(x[1], bez=g) for g in jm])
    assert abs(a["chyba"] - np.sqrt((len(J) - 1) / len(J) * ((J - J.mean()) ** 2).sum())) < 1e-9
    return f"rozdíl pod 1e-9, skupin {len(jm)}"


def test_znama_odpoved():
    ven = {}
    for dr in z.DRUHY:
        for S in (0, .5, 1):
            m = [j.odhad(sv.svet(VZORY, dr, S, rng), [.753, .247])["S"] for _ in range(1500)]
            ven[f"{dr} {S}"] = round(float(np.mean(m)), 3)
            assert abs(np.mean(m) - S) <= .03, ven
    return ven


def test_latka():
    """stálé tempo + společné roční výkyvy AR(1): S opravdu vychází kolem Z, ne kolem 1"""
    s, S, Z = SADY[0], [], []
    n, g, I = len(s.roky), s.L.shape[1], len(s.polozky)
    for _ in range(300):
        u = rng.normal(size=(n, I)) * 1.5
        for t in range(1, n): u[t] = .4 * u[t - 1] + np.sqrt(1 - .16) * u[t]
        L = np.cumsum(u + rng.normal(size=I) * 1.2, 0)[:, None] / 100 + np.cumsum(rng.normal(size=(n, g, I)), 0) / 100
        L[:, np.isnan(s.L[0])] = np.nan
        x = s._replace(L=L)
        c, v = j.slozky(*(lambda T: (T[:-1], T[1:]))(j.tempa(L, s.roky, j.obdobi(s.hranice))))
        S.append(c.sum() / v.sum()); Z.append(j.latka(x)["Z"])
    assert abs(np.mean(S) - np.mean(Z)) < .04 and np.mean(S) < .9, (np.mean(S), np.mean(Z))
    return f"S {np.mean(S):.3f}, laťka {np.mean(Z):.3f}"


def test_vety():
    def v(S, chyba, sady=None, tri=None, k19=None, Z=.674):
        q = lambda x: {"S": S if x is None else x}
        return j.zaver({"S": S, "chyba": chyba, "S_sad": sady or [S, S]}, 2, Z, q(tri), q(k19))
    for a, kod in (((.8, .1), "většina vydržela"), ((.2, .05), "většina zmizela"), ((.45, .1), "oba tábory"), ((.6, .1), "padlo střídání"),
                   ((.3, .16), "padlo stálé tempo"), ((.4, .25), "nevíme"), ((.8, .1, [1.1, .5]), "bez závěru"),
                   ((.8, .1, None, .5), "bez závěru"), ((.8, .1, None, None, 1.1), "bez závěru"), ((.8, .1, [1., .55], .6, .6), "většina vydržela")):
        assert v(*a)["kod"] == kod, (a, v(*a))
    assert "zrychlil" in v(1.5, .1)["dovetky"][0] and "obrátilo" in v(-.5, .1)["dovetky"][1]
    assert "průkazně zbyla" in v(.25, .1)["dovetky"][1] and "celý" in v(.1, .1)["dovetky"][1]
    assert "vyvráceno není" in v(.8, .1)["dovetky"][0] and "ubylo víc" in v(.65, .05, Z=.9)["dovetky"][0]
    assert "neumíme odlišit" in v(.2, .1, Z=.3)["dovetky"][0]
    assert "Padlo i stálé" in v(.2, .05)["dovetky"][0] and "0,67, ne 1" in v(.2, .05)["dovetky"][-1]
    assert "rozmezí 35 až 75 %" in v(.45, .1)["veta"] and "žádnému táboru" in v(.8, .1, [1.1, .5])["dovetky"][0]
    assert not v(.8, .1, None, .5)["dovetky"] and not v(.8, .1, [.5, 1.1])["dovetky"]
    return "23 případů"


def test_predpoved_proti_vete():
    """věta o prodlužování musí přiznat sadu, ve které předpověď vyšla opačně"""
    def s(S, trva, stoji):
        q = {"S": S, "chyba": .02, "S_sad": [S, S], "chyba_sad": [.02, .02]}
        p = {n: {"naskok_trva": a, "zastavi_se": b} for n, a, b in zip(j.HRANICE, trva, stoji)}
        v = o.souhrn({n: q for n in ("hlavni", "tri_roky", "konec_2019", "jen_zbozi", "bez_peti_nejsilnejsich")} | {"predpoved": p},
                     {"nasobek_chyby": 2, "Z": .674})
        return [x for x in v["dovetky"] if "neplatí u" in x]
    assert not s(.8, (1, 1), (2, 2)) and not s(.2, (2, 2), (1, 1))
    assert ["výrobců" in x and "zastaví" in x for x in s(.8, (1, 2), (2, 1))] == [True]
    assert ["spotřebitelských" in x and "trvá" in x for x in s(.2, (1, 2), (2, 1))] == [True]
    return "4 případy"


def test_hranice():
    a = j.obdobi([1996, 2005, 2015, 2025], True)
    assert a == [([1996, 1997, 1998], [2002, 2003, 2004], 6), ([2006, 2007, 2008], [2012, 2013, 2014], 6), ([2016, 2017, 2018], [2023, 2024, 2025], 7)]
    return "tříleté hranice podle plánu"


def test_doprovodna_cisla():
    """když se tempa přesně opakují, zůstane celá desetina a nejlepší předpověď je „trvá“; když ne, naopak"""
    s, L0 = SADY[1], SADY[1].L
    n = len(s.roky); i12 = s.roky.index(2012); t = np.arange(n)[:, None, None]
    c = rng.normal(size=len(s.polozky)); m = np.where(np.isnan(L0[0]), np.nan, 0.)
    trva = s._replace(L=t * c / 100 + m); stoji = s._replace(L=np.minimum(t, i12) * c / 100 + m)
    a, b = o.predpoved(trva), o.predpoved(stoji)
    # malá odchylka vzniká tím, že každá země má jiný výběr položek, a tedy jiný průměr
    assert abs(o.desetina(trva)["zustalo"] - 1) < .05 and min(a, key=a.get) == "naskok_trva"
    assert abs(o.desetina(stoji)["zustalo"]) < .05 and min(b, key=b.get) == "zastavi_se"
    return "desetina 1 a 0, předpověď vybere správné pravidlo"


def test_preruseni():
    with tempfile.TemporaryDirectory() as t:
        def beh(sl, **k):
            return subprocess.Popen([PY, str(ZDE / "ostry.py"), "--nanecisto", "0.5", f"{t}/{sl}"], stdout=subprocess.DEVNULL,
                                    stderr=subprocess.PIPE, env=os.environ | k)
        assert beh("a").wait() == 0
        zabito = 0; random.seed(1)
        for _ in range(6):
            p = beh("b", PAUZA="0.4"); konec = time.time() + 60
            hotovo = len(list(pathlib.Path(t, "b").glob("*.json")))
            while len(list(pathlib.Path(t, "b").glob("*.json"))) <= hotovo and time.time() < konec and p.poll() is None: time.sleep(.02)
            time.sleep(random.random() * .4)
            if p.poll() is None: p.send_signal(signal.SIGKILL); zabito += 1
            p.wait()
        assert beh("b").wait() == 0
        sou = lambda d: {f.name: f.read_bytes() for f in pathlib.Path(t, d).glob("*.json")}
        assert sou("a") == sou("b") and len(sou("a")) == 14, (len(sou("a")), len(sou("b")))
        f = pathlib.Path(t, "a", "hlavni.json"); x = json.loads(f.read_text()); x["razitko"] = "jiné"; f.write_text(json.dumps(x))
        p = beh("a"); assert p.wait() != 0 and b"STOP" in p.stderr.read()
    return f"{zabito} násilných ukončení, 14 souborů totožných, cizí mezivýsledek odmítnut"


def test_pojistka():
    p = subprocess.run([PY, str(ZDE / "ostry.py")], capture_output=True)
    assert p.returncode != 0 and not (o.VYS / "ostry").exists()
    return "bez --schvaleno nic nespočítá"


if __name__ == "__main__":
    ven = {}
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            t = time.time(); ven[n] = f(); print(f"OK {n} ({time.time() - t:.0f} s): {ven[n]}", flush=True)
    (o.VYS / "testy.json").write_text(json.dumps(ven, ensure_ascii=False, indent=1))
