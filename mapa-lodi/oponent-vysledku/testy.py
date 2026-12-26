"""Čtyři testy z TESTY-PREDEM.md. Vlastní program, autorův kód nevolá.

nice -n 15 uv run --no-project --with rasterio --with numpy --with pyproj \
    python testy.py <data autora> > vypis-testu.txt
"""
import csv, json, re, sys
from pathlib import Path

import numpy as np
import rasterio
from pyproj import Transformer

DATA = Path(sys.argv[1])
MEZI = DATA / "mezi"
STUDIE = Path(__file__).parent.parent
PRAH = 400 * 8760 * 6
MESICU = 74
CSV = {r["zeme"]: r for r in csv.DictReader(open(STUDIE / "vysledky/evropa.csv"))}
ZEME = [z for z in CSV if not z.startswith("CELEK")]
JS = json.loads((STUDIE / "vysledek_evropa.json").read_text())
ROKY = (2017, 2018, 2019, 2020)

em = []
for rok in ROKY:
    with rasterio.open(next(MEZI.glob(f"emodnet_{rok}_*.tif"))) as f:
        T, d = f.transform, f.read(1, masked=True)
        em.append((T.c // 1000, T.f // 1000, np.where(np.ma.getmaskarray(d), np.nan, d.data)))


def hodnoty(x, y):
    out = []
    for x0, y1, d in em:
        s, r = (x - x0).astype(int), (y1 - 1 - y).astype(int)
        ok = (s >= 0) & (s < d.shape[1]) & (r >= 0) & (r < d.shape[0])
        h = np.full(len(x), np.nan)
        h[ok] = d[r[ok], s[ok]]
        out.append(h)
    return np.stack(out)


def prumer(h):
    n = np.isfinite(h).sum(0)
    return np.where(n > 0, np.nansum(h, 0) / np.maximum(n, 1), np.nan)


B = {}
for z in ZEME:
    q = dict(np.load(next(MEZI.glob(f"evropa/bunky_{z}_lem_*.npz"))))
    h = hodnoty(q["x"], q["y"])
    B[z] = dict(x=q["x"], y=q["y"], w=q["w"].sum(0), a=q["a"].sum(0), n=q["n"].sum(0), h=h, r=prumer(h))

print("=== TEST 1: kolik A by přešlo práh i se správnými počty, % A (nejvýhodnější odhad)")
CETNOSTI = (1, 10, 60, 360, 1800)
celkem, Acelk, nejvic = np.zeros(len(CETNOSTI)), 0, 0
for z, b in B.items():
    m = np.nan_to_num(np.nanmax(np.where(np.isfinite(b["h"]), b["h"], -1), 0), nan=0).clip(0)
    v = [b["a"][m * MESICU * c >= PRAH].sum() for c in CETNOSTI]
    A = b["a"].sum()
    celkem += v
    Acelk += A
    nejvic = max(nejvic, m[b["w"] > 0].max())
    print(z, *(f"{100 * k / A:.3f}" if A else "–" for k in v), f"nejvyšší h/km²/měsíc ve W {m[b['w'] > 0].max():.0f}")
print("CELEK", *(f"{100 * k / Acelk:.4f}" for k in celkem), "km²", celkem.round(1), "četnosti", CETNOSTI)
print(f"nejvyšší hodnota {nejvic:.0f} -> {nejvic * MESICU / 1e6:.2f} milionu hlášení při 1/h; nutná četnost {PRAH / nejvic / MESICU:.1f}/h")
vse = np.concatenate([np.stack([b["a"], np.nanmax(np.where(np.isfinite(b["h"]), b["h"], 0), 0)]) for b in B.values()], 1)
p = np.argsort(-vse[1]); kum = np.cumsum(vse[0][p]) / vse[0].sum()
print(f"5 % A by prošlo až při {PRAH / MESICU / vse[1][p][np.searchsorted(kum, .05)]:.0f} hlášeních za hodinu")

print("\n=== TEST 2: podíl nadprahových buněk v pořadí, kontrola posunutým řádkem")
with rasterio.open(next(MEZI.glob("lode_vyrez_*.tif"))) as f:
    lod, tl = f.read(1), f.transform
    nodata = f.nodata
rad, sl = np.nonzero((lod >= PRAH) & (lod != nodata))
val = lod[rad, sl].astype(np.int64)
S = 100_000
klic = rad.astype(np.int64) * S + sl
X, Y = Transformer.from_crs(4326, 3035, always_xy=True).transform(
    tl.c + (sl + .5) * tl.a, tl.f + (rad + .5) * tl.e)
km = np.floor(np.array(Y) / 1000).astype(np.int64) * S + np.floor(np.array(X) / 1000).astype(np.int64)


def v_poradi(i, posun):
    r = rad[i] + posun
    pos = np.searchsorted(klic, r * S + sl[i])
    ok = np.zeros(len(i), bool)
    for k in range(-10, 11):
        j = pos + k
        d = (j >= 0) & (j < len(klic)) & (j != i)
        jj = np.where(d, j, 0)
        d &= rad[jj] == r
        ok |= d & (np.abs(val[jj] - val[i]) <= np.abs(sl[jj] - sl[i]) + 10)
    return ok


rng = np.random.default_rng(1)
for z, b in B.items():
    kde = b["a"] > 0
    i = np.flatnonzero(np.isin(km, b["y"][kde].astype(np.int64) * S + b["x"][kde].astype(np.int64)))
    if not len(i):
        print(z, "žádná nadprahová buňka")
        continue
    a = 100 * v_poradi(i, 0).mean()
    k = 100 * v_poradi(i, rng.integers(20, 201, len(i)) * rng.choice([-1, 1], len(i))).mean()
    verd = "NEPROKÁZÁNA" if a < 50 or k >= 5 else "PROKÁZÁNA" if a >= 90 else "ZČÁSTI"
    print(z, len(i), f"v pořadí {a:.1f} %, kontrola {k:.2f} %", verd)

print("\n=== TEST 3: klidné vyřazené moře: nejmenší možné / skutečné / náhodné, km²; podíl nejmenšího ve skutečném")
for t in (0.25, 1, 3, 10):
    s = np.zeros(3)
    for z, b in B.items():
        ok = np.isfinite(b["r"])
        w, a, r = b["w"][ok], b["a"][ok], b["r"][ok]
        W0, A = w[r < t].sum(), a.sum()
        t3 = np.array([max(0, A - (w.sum() - W0)), a[r < t].sum(), A * W0 / w.sum()])
        s += t3
        if t == 3:
            print("  ", z, *t3.round(0), f"nutných {100 * t3[0] / t3[1]:.1f} %" if t3[1] else "–")
    W0 = sum(b["w"][b["r"] < t].sum() for b in B.values())
    Wk = sum(b["w"][np.isfinite(b["r"])].sum() for b in B.values())
    print(f"práh {t}: {s.round(0)} nutných {100 * s[0] / s[1]:.1f} %, proti náhodě {100 * (s[1] / s[2] - 1):+.1f} %, "
          f"klidné ztraceno {100 * s[1] / W0:.1f} %, rušné ztraceno {100 * (sum(b['a'][np.isfinite(b['r'])].sum() for b in B.values()) - s[1]) / (Wk - W0):.1f} %")

print("\n=== TEST 4a: text proti CSV")
JMENA = dict(zip("Británie Norsko Itálie Řecko Švédsko Francie Španělsko Dánsko Irsko Finsko Chorvatsko Nizozemsko Portugalsko Německo Estonsko Rumunsko Lotyšsko Polsko Bulharsko Albánie Litva".split(),
                 "GB NO IT GR SE FR ES DK IE FI HR NL PT DE EE RO LV PL BG AL LT".split()))
JMENA |= {"Černá Hora": "ME", "Belgie": "BE", "Slovinsko": "SI", "Bosna": "BA", "**Všech 25 zemí**": "CELEK", "**Bez Dánska a Řecka**": "CELEK_BEZ_DK_GR"}
SLOUPCE = "posuzovane_more_km2 vyrazeno_km2 vyrazeno_proc klidne_vyrazene_km2 klidne_proc_vyrazeneho klidne_proc_posuzovaneho_more H_minus_F prinos".split()
text = (STUDIE / "vysledky/VYSLEDEK-EVROPA.md").read_text()
chyb = radku = 0
for l in text.splitlines():
    c = [x.strip() for x in l.strip("|").split("|")]
    if len(c) == 10 and c[0] in JMENA:
        radku += 1
        for s, v in zip(SLOUPCE, c[1:9]):
            des = len(v.split(",")[1]) if "," in v else 0
            pravda = CSV[JMENA[c[0]]][s]
            if v == "–":
                spatne = pravda != ""
            else:
                spatne = abs(float(v.replace(" ", "").replace(",", ".")) - float(pravda)) > .5 * 10**-des + 1e-6
            if spatne:
                chyb += 1
                print("  NESEDÍ", c[0], s, v, pravda)
print(f"řádků {radku}, chyb {chyb}")

print("\n=== TEST 4b, 4c: přepočet čísel a verdiktů")


def spocti(b, r, t):
    ok = np.isfinite(r)
    w, a, n, bu = b["w"][ok], b["a"][ok], b["n"][ok], r[ok] >= t
    W1, W0, A1, A0 = w[bu].sum(), w[~bu].sum(), a[bu].sum(), a[~bu].sum()
    HF = A1 / W1 - A0 / W0 if W1 and W0 else None
    kon = (A1 + A0) / n.sum() * (n[bu].sum() / W1 - n[~bu].sum() / W0) if HF is not None and n.sum() else 0
    return dict(W=W1 + W0, L=100 * (A1 + A0) / (W1 + W0), ru=100 * W1 / (W1 + W0), A0=A0,
                H=A1 / W1 if W1 else None, F=A0 / W0 if W0 else None, HF=HF, pr=None if HF is None else HF - kon)


def verdikt(o):
    if o["L"] < 3: return "skoro nemění"
    if not 1 <= o["ru"] <= 99: return None
    if o["HF"] < .2: return "nerozliší"
    return "jen lodě" if o["pr"] < .1 else "sleduje"


KLIC = {"skoro nemění": "Vadná mapa", "nerozliší": "Model nevylučuje", "jen lodě": "Místa trochu", "sleduje": "Vyloučení zčásti"}
nej, V, H = 0, {}, {}
for z, b in B.items():
    o = H[z] = spocti(b, b["r"], 3)
    r = CSV[z]
    rozd = [100 * abs(o[k] - float(r[s])) for k, s in (("H", "H"), ("F", "F"), ("HF", "H_minus_F"), ("pr", "prinos"))]
    rozd += [abs(100 * b["a"].sum() / b["w"].sum() - float(r["vyrazeno_proc"])), 100 * abs(o["A0"] - float(r["klidne_vyrazene_km2"])) / b["w"].sum()]
    for t in ("0.25", "1", "10"):
        rozd.append(100 * abs(spocti(b, b["r"], float(t))["A0"] - float(r[f"klidne_vyrazene_km2_prah_{t}"])) / b["w"].sum())
    if max(rozd) > .01: print("  ROZDÍL", z, np.round(rozd, 4))
    nej = max(nej, max(rozd))
    if b["w"].sum() < 500:
        assert CSV[z]["zaver"].startswith("Verdikt se nedává"), z
        continue
    c = JS["země"][z]["varianty"]["cesta B"]
    var = [verdikt(spocti(b, b["r"], t)) for t in (.25, 1, 10)] + [verdikt(spocti(b, h, 3)) for h in b["h"]]
    var.append(verdikt(dict(L=c["L_proc"], ru=c["rusne_proc_W"], HF=c["HF"], pr=c["prinos"])))
    hl = verdikt(o)
    pevny = all(v in (None, hl) for v in var)
    V[z] = hl
    if not r["hlavni_verdikt"].startswith(KLIC[hl]) or (r["pevny"] == "True") != pevny:
        print("  JINÝ VERDIKT", z, hl, pevny, r["hlavni_verdikt"], r["pevny"])
    print("  ", z, hl, "pevný" if pevny else "mění se: " + ", ".join(f"{n}={v}" for n, v in zip(("0,25", "1", "10", *ROKY, "B"), var) if v not in (None, hl)))
print(f"největší rozdíl 4b: {nej:.6f} p. b.")
for nazev, zz in (("25 zemí", ZEME), ("bez DK a GR", [z for z in ZEME if z not in ("DK", "GR")])):
    u = [H[z] for z in zz if H[z]["HF"] is not None]
    va = np.array([o["W"] * o["ru"] * (100 - o["ru"]) for o in u])
    hf, pr = (np.average([o[k] for o in u], weights=va) for k in ("HF", "pr"))
    W, A = (sum(B[z][k].sum() for z in zz) for k in "wa")
    hl = verdikt(dict(L=100 * A / W, ru=50, HF=hf, pr=pr))
    sh = 100 * sum(H[z]["W"] for z in zz if V.get(z) == hl) / sum(H[z]["W"] for z in zz if z in V)
    print(nazev, f"W {W:.0f} A {A:.0f} L {100 * A / W:.3f} H−F {hf:.4f} přínos {pr:.4f} verdikt {hl}, shoda {sh:.1f} % ->", "platí" if sh >= 75 else "země se liší")
