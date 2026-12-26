"""Hlavní test: FitzRoy proti kombinaci setrvalosti a obvyklého větru.

  hlavni.py --umela        zkouška na umělých datech (P8–P10), navazuje podle data/umela.jsonl
  hlavni.py                ostrý běh; vyžaduje vysledky/SCHVALENO.txt a data/ostra/{predpoved,skutecnost}.csv
"""
import argparse, csv, datetime as dt, json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from vitr import KRAJE, bod, kraj, sloupec, vysec
K = Path(__file__).resolve().parent.parent
VAHY = np.arange(0, 1.01, .1)
R = np.pi / 180


def podil(st, w, o):
    """Podíl stanic uvnitř výseče. st (n,), w (n,), o (n, stanice) s NaN."""
    d = np.abs((o - st[:, None] + 180) % 360 - 180)
    ok = ~np.isnan(o)
    return ((d <= w[:, None] / 2 + 1e-6) & ok).sum(1) / np.maximum(ok.sum(1), 1)


def stred(o):
    """Vektorový průměr směrů, jednotková délka."""
    v = np.nansum(np.stack([np.cos(o * R), np.sin(o * R)], -1), -2)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def na_mriz(u, c):
    """Posune střed soupeře na stejnou mřížku, na jaké leží FitzRoyova výseč. Jinak by hrany výseče zachytily různý počet dílků růžice."""
    return c + np.round(((u - c + 180) % 360 - 180) / 22.5) * 22.5


def souperi(c, w, dnes, zitra, skup, rok, i_stred=False):
    """Podíly soupeřů pro řádky (kraj, den). skup = kraj×měsíc, rok = rok; učí se jen z ostatních let."""
    n = len(c); mr = np.arange(0, 360, 11.25); up = stred(dnes)
    ob = np.zeros(n)
    hist = {}
    b = np.where(np.isnan(zitra), -1, np.round(np.nan_to_num(zitra) / 11.25).astype(int) % 32)
    for g in np.unique(skup):
        for r in np.unique(rok):
            m = (skup == g) & (rok != r)
            h = np.bincount(b[m][b[m] >= 0], minlength=32).astype(float)
            for ww in np.unique(w[(skup == g) & (rok == r)]):
                kr = np.arange(32) * 11.25
                inn = np.abs((kr[None] - mr[:, None] + 180) % 360 - 180) <= ww / 2 + 1e-6
                # plochá maxima: střed nejlepších poloh kolem nejčastějšího větru
                s = inn @ h; hist[g, r, ww] = mr[np.flatnonzero(s >= s.max() - 1e-9)]
    prum = {}
    for g in np.unique(skup):
        for r in np.unique(rok):
            m = (skup == g) & (rok != r); prum[g, r] = stred(zitra[m].reshape(1, -1))[0]
    for i in range(n):
        x = hist[skup[i], rok[i], w[i]]; p = prum[skup[i], rok[i]]
        ob[i] = x[np.argmax(np.cos(x * R) * p[0] + np.sin(x * R) * p[1])]
    uo = np.stack([np.cos(ob * R), np.sin(ob * R)], -1)
    H = []
    for a in VAHY:
        v = a * up + (1 - a) * uo
        H.append(podil(na_mriz(np.arctan2(v[:, 1], v[:, 0]) / R % 360, c), w, zitra))
    H = np.array(H); komb = np.zeros(n); vaha = {}
    for r in np.unique(rok):
        a = int(np.argmax(H[:, rok != r].mean(1))); vaha[int(r)] = round(float(VAHY[a]), 1); komb[rok == r] = H[a, rok == r]
    s = {"setrvalost": H[-1], "obvykly": H[0], "kombinace": komb}
    return (s, vaha, ob) if i_stred else (s, vaha)


def souhrn(x, den, nb=2000, seed=1):
    """Průměr krajů v dni, pak dnů; bootstrap po týdnech."""
    ud, ix = np.unique(den, return_inverse=True); d = np.bincount(ix, x) / np.bincount(ix)
    _, t = np.unique(ud // 7, return_inverse=True); S = np.bincount(t, d); N = np.bincount(t); nt = len(N)
    j = np.random.default_rng(seed).integers(nt, size=(nb, nt)); b = S[j].sum(1) / N[j].sum(1)
    m = d.mean(); p = min(1, 2 * min((b <= 0).mean(), (b >= 0).mean()) + 1 / nb)
    return dict(d=100 * m, se=100 * b.std(), ci95=list(100 * np.quantile(b, [.025, .975])), ci90=list(100 * np.quantile(b, [.05, .95])), p=p, dni=len(ud))


def zaver(s):
    if s["p"] <= .05: return "FitzRoy uměl víc než jednoduché pravidlo" if s["d"] > 0 else "jednoduché pravidlo bylo lepší"
    return "prakticky stejné" if -5 < s["ci90"][0] and s["ci90"][1] < 5 else "nerozhodnuto"


# ---------- umělá data ----------
def pocasi(roky, r, par=(.45, 1.15, .75, .55)):
    """Umělý denní vítr: společná a krajová složka s denní pamětí, převládající západ, šum stanic. Vrací směry (dny, 6 krajů, 4 stanice)."""
    ro, spol, kra, st = par; n = roky * 365
    def ar(tvar):
        e = r.normal(size=(n,) + tvar); x = np.empty_like(e); x[0] = e[0]
        for i in range(1, n): x[i] = ro * x[i - 1] + np.sqrt(1 - ro * ro) * e[i]
        return x
    mes = (np.arange(n) % 365) / 365 * 2 * np.pi
    stredni = np.stack([-.25 + .15 * np.cos(mes), -.65 + .3 * np.sin(mes)], -1)[:, None]   # (sever, východ), odkud vane
    v = stredni + spol * ar((1, 2)) + kra * ar((6, 2))
    s = v[:, :, None] + st * r.normal(size=(n, 6, 4, 2))
    return v, np.round(np.arctan2(s[..., 1], s[..., 0]) / R / 22.5) * 22.5 % 360


def umely_pokus(roky, r, sirky, um, pouz, chybi):
    """um = podíl znalosti zítřka v předpovědi; vrací řádky pro soupeři()."""
    v, o = pocasi(roky, r); o = np.where(r.random(o.shape) < chybi, np.nan, o)
    n = len(o) - 1; dny = np.arange(n); pr = dny[dny % 7 != 6]                        # v neděli se nepředpovídá
    pr = pr[pr % 7 != 5]                                                               # po sobotě není list
    f = um * v[pr + 1] + (1 - um) * v[pr] + .9 * r.normal(size=v[pr].shape)
    w = r.choice(sirky, size=f.shape[:2]); posun = np.where((w / 22.5) % 2 == 0, 0, 11.25)
    c = np.round((np.arctan2(f[..., 1], f[..., 0]) / R - posun) / 22.5) * 22.5 + posun
    den = np.repeat(pr, 6); kr = np.tile(np.arange(6), len(pr))
    a, b = o[pr].reshape(-1, 4), o[pr + 1].reshape(-1, 4)
    m = (r.random(len(den)) < pouz) & ((~np.isnan(a)).sum(1) >= 2) & ((~np.isnan(b)).sum(1) >= 2)
    return c.ravel()[m] % 360, w.ravel()[m], a[m], b[m], (kr * 12 + den % 365 * 12 // 365)[m], (den // 365)[m], den[m]


def jedno(x):
    c, w, a, b, g, rok, den = x; s, _ = souperi(c, w, a, b, g, rok); f = podil(c, w, b)
    return f, s, den


def umela(vst):
    sirky, pouz, chybi = np.array(vst["sirky"]), vst["pouzitelnost"], vst["chybi"]
    out = K / "data" / "umela.jsonl"; hot = [json.loads(l) for l in out.open()] if out.exists() else []
    if not any(h["typ"] == "kal" for h in hot):
        # pravdivá δ pro různou míru umění: 60 nezávislých čtyřletí
        tab = []
        for um in np.linspace(0, 1, 9):
            z = []
            for i in range(60):
                f, s, _ = jedno(umely_pokus(4, np.random.default_rng([9, i]), sirky, um, pouz, chybi))
                z.append([100 * (f - s[k]).mean() for k in ("kombinace", "setrvalost", "obvykly")] + [100 * s[k].mean() for k in s])
            tab.append([float(um)] + np.mean(z, 0).round(3).tolist()); print("umění", tab[-1], flush=True)
        t = np.array(tab); um = [float(np.interp(c, t[:, 1], t[:, 0])) for c in (0, 8)]
        # pravda v nalezených bodech
        pravda = [float(np.mean([(lambda q: souhrn(q[0] - q[1]["kombinace"], q[2], 2)["d"])(jedno(umely_pokus(4, np.random.default_rng([8, i]), sirky, u, pouz, chybi))) for i in range(400)])) for u in um]
        hot.append(dict(typ="kal", tab=tab, um=um, pravda=pravda)); out.open("a").write(json.dumps(hot[-1]) + "\n")
    kal = next(h for h in hot if h["typ"] == "kal"); hotovo = {(h["vloz"], h["i"]) for h in hot if h["typ"] == "pokus"}
    with out.open("a") as fo:
        for v, um in zip((0, 8), kal["um"]):
            for i in range(500):
                if (v, i) in hotovo: continue
                r = np.random.default_rng([v + 1, i]); x = umely_pokus(4, r, sirky, um, pouz, chybi); f, s, den = jedno(x)
                h = dict(typ="pokus", vloz=v, i=i, **souhrn(f - s["kombinace"], den))
                if i < 100:      # F1: každý list se otočí o vlastní násobek 22,5°
                    c, w, a, b, g, rok, den = x; ot = r.integers(16, size=(2, den.max() + 1)) * 22.5
                    f1, s1, _ = jedno((c, w, (a + ot[0][den][:, None]) % 360, (b + ot[1][den][:, None]) % 360, g, rok, den))
                    h["f1"] = {k: 100 * (f1 - s1[k]).mean() for k in s1}
                fo.write(json.dumps(h) + "\n"); fo.flush()
    hot = [json.loads(l) for l in out.open()]
    vys = dict(kalibrace=kal["tab"], umeni=kal["um"], pravda=kal["pravda"])
    for v, pr in zip((0, 8), kal["pravda"]):
        P = [h for h in hot if h["typ"] == "pokus" and h["vloz"] == v]; d = np.array([h["d"] for h in P])
        vys[f"vlozeno_{v}"] = dict(pokusu=len(P), prumer=d.mean(), zkresleni=d.mean() - pr, rozptyl=d.std(), se=np.mean([h["se"] for h in P]),
            kryti=np.mean([h["ci95"][0] <= pr <= h["ci95"][1] for h in P]), mdd=2.8 * d.std(), dvojic_dnu=np.mean([h["dni"] for h in P]), zavery={z: sum(zaver(h) == z for h in P) for z in {zaver(h) for h in P}},
            f1={k: np.mean([h["f1"][k] for h in P if "f1" in h]) for k in P[0]["f1"]})
    (K / "vysledky" / "umela.json").write_text(json.dumps(vys, ensure_ascii=False, indent=1, default=float)); print(json.dumps(vys, ensure_ascii=False, indent=1, default=float))


# ---------- ostrý běh ----------
def ostry():
    if not (K / "vysledky" / "SCHVALENO.txt").exists(): sys.exit("Chybí vysledky/SCHVALENO.txt. Ostrý běh není schválen.")
    O = K / "data" / "ostra"; D = dt.date.fromisoformat; obs = {}; predp = {}
    for r in csv.DictReader((O / "skutecnost.csv").open()):       # datum, stanice, smer, sila, xsila, xsmer
        s = "".join(ch for ch in r["stanice"].lower() if ch.isalpha())
        obs.setdefault(D(r["datum"]), {})[s] = tuple(None if str(r[f]).strip() == "0" else bod(r[k]) for k, f in (("smer", "sila"), ("xsmer", "xsila")))
    for r in csv.DictReader((O / "predpoved.csv").open()):        # datum listu, poradi, kraj, den (1/2), text
        predp.setdefault((D(r["datum"]), int(r["den"])), []).append((int(r["poradi"]), r["kraj"], r["text"]))
    vys = {}
    for jm, den_, ix, posun, od, do in (("hlavni_8h", 1, 0, 1, "1861-08-01", "1865-04-30"), ("nejvetsi_sila", 1, 1, 2, "1861-08-01", "1865-04-30"),
                                        ("druhy_den_8h", 2, 0, 2, "1861-08-01", "1865-04-30"), ("po_smrti_8h", 1, 0, 1, "1865-05-01", "1866-12-31")):
        X = []
        for (d, dd), rr in sorted(predp.items()):
            z = d + dt.timedelta(posun)
            if dd != den_ or not D(od) <= d <= D(do) or d not in obs or z not in obs: continue
            if ix == 1 and d + dt.timedelta(1) not in obs: continue  # sloupec by pokrýval víc dní
            rr.sort(); tx = sloupec([t for *_, t in rr])
            for (_, kn, _), t in zip(rr, tx):
                k = kraj(kn); v = vysec(t)[0] if k else None
                if not v: continue
                a, b = ([(obs[q].get(s) or (None, None))[j] for s in KRAJE[k]] for q, j in ((d, 0), (z, ix)))
                a, b = (np.array([np.nan if y is None else y for y in q] + [np.nan] * (12 - len(q))) for q in (a, b))
                if min((~np.isnan(a)).sum(), (~np.isnan(b)).sum()) < 2: continue
                X.append((v[0], v[1], a, b, list(KRAJE).index(k) * 12 + z.month - 1, z.year, d.toordinal()))
        if len({x[5] for x in X}) < 2: continue
        c, w, a, b, g, rok, den = (np.array(q) for q in zip(*X)); s, vaha, stred_obv = souperi(c, w, a, b, g, rok, True); f = podil(c, w, b)
        vys[jm] = {"FitzRoy": 100 * f.mean(), "vaha": vaha} | {k: souhrn(f - s[k], den) | {"podil": 100 * s[k].mean()} for k in s}
        if jm == "hlavni_8h":
            vys["zaver"] = zaver(vys[jm]["kombinace"]); r = np.random.default_rng(2); F = []
            for _ in range(200):      # F2: skutečnost z téhož kraje a měsíce jiného roku
                j = np.array([r.choice(q) if len(q := np.flatnonzero((g == g[i]) & (rok != rok[i]))) else -1 for i in range(len(c))]); m = j >= 0
                F.append(100 * (podil(c[m], w[m], b[j[m]]) - podil(na_mriz(stred_obv[m], c[m]), w[m], b[j[m]])).mean())
            vys["F2_prehozene_minus_obvykly"] = {"prumer": np.mean(F), "rozptyl": np.std(F)}
    (K / "vysledky" / "HLAVNI.json").write_text(json.dumps(vys, ensure_ascii=False, indent=1, default=float)); print(json.dumps(vys, ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--umela", action="store_true"); a = p.parse_args()
    umela(json.loads((K / "vysledky" / "prepisy-souhrn.json").read_text())["vstup_umela"]) if a.umela else ostry()
