"""Otevře klíč a vyhodnotí oba průchody. Délky ze čtverců ani hustoty se nevypisují, jen poměry průchodů."""
import json
from collections import defaultdict

import numpy as np
from shapely.geometry import LineString, box

from spolecne import DATA, SEED, VYSLEDKY, uloz_json

DOSAH, UHEL = 6, 25


def zpet(x, y, c):
    """Bod listu (px) → metry od JZ rohu původního výřezu."""
    s = c["strana"]
    x, y = np.clip(x - c["x"], 0, s), np.clip(y - c["y"], 0, s)
    for _ in range(c["rot"]):
        x, y = s - y, x
    if c["zrc"]:
        x = s - x
    return x / 4, (s - y) / 4


def nacti(p):
    """kód výřezu → [(třída, body v metrech)]"""
    man = json.loads((DATA / f"manifest_{p}.json").read_text())
    out, videno = defaultdict(list), set()
    for r in (VYSLEDKY / f"znacky_{p}.txt").read_text().splitlines():
        if not r.strip() or r[0] == "#":
            continue
        cis, tr, *body = r.split()
        videno.add(cis)
        if tr == "-":
            continue
        assert tr in "MDCS" and len(body) >= 2, r
        P = [tuple(map(float, b.split(","))) for b in body]
        mx, my = np.mean(P, 0)
        c = next((c for c in man[cis] if c["x"] <= mx <= c["x"] + c["strana"] and c["y"] <= my <= c["y"] + c["strana"]), None)
        assert c, r
        out[c["kod"]].append((tr, [zpet(*b, c) for b in P]))
    chybi = set(man) - videno
    assert not chybi, f"{p}: neoznačené listy {sorted(chybi)}"
    return out


def kryti(cil, znacky, tridy):
    """Podíl délky cíle, který leží do 6 m od značky dané třídy s podobným směrem."""
    A, B = map(np.array, cil)
    L = np.hypot(*(B - A))
    u = (B - A) / L
    T = A + np.arange(0.5, L, 1)[:, None] * u
    ok = np.zeros(len(T), bool)
    for tr, body in znacky:
        if tr not in tridy:
            continue
        for p, q in zip(body, body[1:]):
            p, q = np.array(p), np.array(q)
            l = np.hypot(*(q - p))
            if l < 1 or abs((q - p) @ u) / l < np.cos(np.radians(UHEL)):
                continue
            w = np.clip((T - p) @ (q - p) / l**2, 0, 1)
            ok |= np.hypot(*(T - p - w[:, None] * (q - p)).T) <= DOSAH
    return ok.mean(), L


def wilson(k, n, z=1.96):
    p = k / n
    s = (p + z * z / 2 / n) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / 4 / n**2) / (1 + z * z / n)
    return [round(100 * (s - h), 1), round(100 * (s + h), 1)]


if __name__ == "__main__":
    klic = json.loads((DATA / "klic.json").read_text())
    Z = {p: nacti(p) for p in "AB"}
    skup = {"mez 1 m": ("mez", 1), "mez 2 m": ("mez", 2), "mez 3 m": ("mez", 3), "styk": ("styk", None),
            "styk bez brázdy": ("styk", 0), "styk s brázdou": ("styk", 9), "dochovaná": ("dochovana", None)}
    kry = {k: {p: {t: kryti(v["cil"], Z[p][k], t)[0] for t in ("MD", "M", "S", "C", "MDCS")} for p in "AB"} for k, v in klic.items()}
    ven = {}
    for n, (typ, s) in skup.items():
        kl = [k for k, v in klic.items() if v["typ"] == typ and
              (s is None or (typ == "mez" and v["sirka"] == s) or (typ == "styk" and (v["sirka"] > 0) == (s > 0)))]
        r = {"n": len(kl)}
        for t in ("MD", "M", "S", "MDCS"):
            zas = {p: sum(kry[k][p][t] >= 0.5 for k in kl) for p in "AB"}
            pr = (zas["A"] + zas["B"]) / 2
            r[t] = dict(A=round(100 * zas["A"] / len(kl), 1), B=round(100 * zas["B"] / len(kl), 1),
                        prumer=round(100 * pr / len(kl), 1), ci=wilson(pr, len(kl)))
        r["shoda_pruchodu_MD"] = round(100 * np.mean([(kry[k]["A"]["MD"] >= .5) == (kry[k]["B"]["MD"] >= .5) for k in kl]), 1)
        ven[n] = r
    # umělé 2 m podle síly kontrastu
    m2 = sorted((k for k, v in klic.items() if v["typ"] == "mez"), key=lambda k: abs(klic[k]["kontrast"]))
    ven["umělé meze podle |kontrastu| (třetiny)"] = [
        dict(kontrast=[round(abs(klic[g[0]]["kontrast"])), round(abs(klic[g[-1]]["kontrast"]))],
             nalezeno=round(100 * np.mean([kry[k][p]["MD"] >= .5 for k in g for p in "AB"]), 1))
        for g in np.array_split(m2, 3)]

    # čtverce: jen poměry
    def delky(p, tr):
        return {k: sum(LineString(b).intersection(box(0, 0, 250, 250)).length for t, b in v if t in tr)
                for k, v in Z[p].items() if k[0] == "c"}
    ven["rozdíl délek A–B v % průměru"] = {}
    for tr in ("M", "MD", "D", "C", "S", "MDS"):
        a, b = sum(delky("A", tr).values()), sum(delky("B", tr).values())
        ven["rozdíl délek A–B v % průměru"][tr] = round(200 * abs(a - b) / (a + b), 1)
    shoda = []
    for p, q in ("AB", "BA"):
        c = [kryti((x, y), Z[q][k], "M") for k, v in Z[p].items() if k[0] == "c" for t, b in v if t == "M"
             for x, y in zip(b, b[1:]) if np.hypot(x[0] - y[0], x[1] - y[1]) > 1]
        shoda.append(round(100 * sum(a * l for a, l in c) / sum(l for _, l in c), 1))
    ven["podíl délky M jednoho průchodu nalezený i druhým (A v B, B v A) v %"] = shoda

    # oprava chyb: matice z jedné poloviny, známá délka v druhé
    rng = np.random.default_rng(SEED + 4)
    radky = {t: np.array([[np.mean([kry[k][p]["MD"] for p in "AB"]) * L, np.mean([kry[k][p]["S"] for p in "AB"]) * L, L]
                          for k, v in klic.items() if v["typ"] == t for L in [np.hypot(*np.subtract(*v["cil"]))]])
             for t in ("mez", "styk")}
    ven["oprava / skutečná délka"] = {}
    for podil in (0.03, 0.1, 0.3, 0.5):
        pom, syr = [], []
        for _ in range(4000):
            H = {t: rng.permutation(len(r)) for t, r in radky.items()}
            uc = {t: radky[t][H[t][:50]].sum(0) for t in radky}
            M = np.array([[uc[t][j] / uc[t][2] for t in ("mez", "styk")] for j in (0, 1)])
            nm = max(1, round(400 * podil))
            te = {t: radky[t][rng.choice(H[t][50:], n)].sum(0) for t, n in (("mez", nm), ("styk", 400 - nm))}
            obs = te["mez"][:2] + te["styk"][:2]
            pom.append(np.linalg.solve(M, obs)[0] / te["mez"][2])
            syr.append(obs[0] / te["mez"][2])
        ven["oprava / skutečná délka"][f"meze tvoří {podil:.0%} hranic"] = dict(
            opraveno=np.quantile(pom, [.5, .025, .975]).round(2).tolist(), neopraveno=round(float(np.median(syr)), 2))
    uloz_json(VYSLEDKY / "vysledky.json", ven)
    print(json.dumps(ven, ensure_ascii=False, indent=1))
