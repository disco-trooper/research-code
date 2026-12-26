"""Nezávislý přepočet hlavního výsledku podle PLAN-2.md (s dodatkem). Psáno bez programu autora.

Spuštění: nice -n 15 uv run --no-project --with numpy,scipy,pandas python prepocet.py <data> [--varianty]
"""

import csv
import glob
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import ndtr, ndtri
from scipy.stats import t as student

OBLASTI = ["WAS", "MD", "NJ", "EPA", "ENY", "WNY", "VA", "OH"]
MESTO = {
    "WAS": "USW00093725", "MD": "USW00013777", "NJ": "USW00013724", "EPA": "USW00013779",
    "ENY": "USW00094728", "WNY": "USC00301010", "VA": "USC00445121", "OH": "USC00331662",
}
# Plán čtyři stanice nejmenuje. Volba: čtyři nejbližší s pokrytím aspoň 90 % v obou obdobích;
# bez Richmondu (posun dne) a bez druhé newyorské stanice pro New York.
MIN_POKRYTI = 0.90
VYNECHANE_STANICE = {"USC00447196", "USC00448984"}
KOREKCE = 1.05


def nacti_cteni(data):
    def tsv(vzor):
        out = {}
        for f in sorted(glob.glob(str(data / "plny" / vzor))):
            with open(f, encoding="utf-8") as h:
                next(h)
                for radek in h:
                    den, obl, stupen = radek.rstrip("\n").split("\t")[:3]
                    out[den, obl] = stupen
        return out

    druhe, treti = tsv("cteni2/D*.tsv"), tsv("cteni3/T*.tsv")
    poslano = set(tsv("balicky/T*.tsv"))
    assert len(druhe) == 84360 and len(poslano) == 7720 and set(treti) == poslano
    return druhe, treti, poslano


def konecne(druhe, treti, poslano, sporne):
    """Stupeň, na kterém se shodnou dvě čtení. Pole mimo balíčky: program souhlasil s modelem.
    Sporné (druhé a třetí se liší) bez hodnot programu: 'chybi', 'druhe' nebo 'treti'."""
    platne = {"0": 0, "1": 1, "2": 2}
    radky = []
    for k, s in druhe.items():
        if k in poslano and treti[k] != s:
            s = {"chybi": None, "druhe": s, "treti": treti[k]}[sporne]
        radky.append((k[0], k[1], platne.get(s, np.nan)))
    return pd.DataFrame(radky, columns=["den", "oblast", "stupen"])


def nacti_stanice(data):
    polohy = {}
    with open(data / "stanice" / "stations.txt") as h:
        for radek in h:
            polohy[radek[:11]] = (float(radek[12:20]), float(radek[21:30]))
    obdobi = [pd.date_range("1896-01-01", "1910-12-31"), pd.date_range("1926-08-01", "1941-07-31")]
    dest = {}
    for f in glob.glob(str(data / "stanice" / "US*.csv")):
        sid = Path(f).stem
        d = pd.read_csv(f, usecols=["DATE", "ELEMENT", "DATA_VALUE", "Q_FLAG"], dtype={"Q_FLAG": str})
        d = d[(d.ELEMENT == "PRCP") & d.Q_FLAG.isna()]
        den = pd.to_datetime(d.DATE.astype(str), format="%Y%m%d")
        dest[sid] = pd.Series((d.DATA_VALUE.to_numpy() > 0).astype(float), index=den.to_numpy())
    dobre = [s for s, v in dest.items() if s not in VYNECHANE_STANICE
             and all(v.index.isin(o).sum() / len(o) >= MIN_POKRYTI for o in obdobi)]

    def vzdalenost(a, b):
        (la, lo), (lb, lob) = polohy[a], polohy[b]
        return np.hypot(la - lb, (lo - lob) * np.cos(np.radians((la + lb) / 2)))

    okoli = {}
    for obl, m in MESTO.items():
        kand = [s for s in dobre if s != m and not (obl == "ENY" and s == "USC00305816")]
        okoli[obl] = sorted(kand, key=lambda s: vzdalenost(m, s))[:4]
    return dest, okoli


def priprav(cteni, dest, okoli):
    """Tabulka po oblastech: stupeň, déšť zítra (y), včera ve městě (v) a podíl mokrých stanic (s)."""
    out = {}
    for obl, t in cteni.groupby("oblast", sort=False):
        den = pd.to_datetime(t.den, format="%Y%m%d")
        vcera = den - timedelta(days=1)
        t = t.assign(
            y=dest[MESTO[obl]].reindex(den + timedelta(days=1)).to_numpy(),
            v=dest[MESTO[obl]].reindex(vcera).to_numpy(),
            s=np.nanmean(np.column_stack([dest[s].reindex(vcera).to_numpy() for s in okoli[obl]]), axis=1),
            mesic=den.dt.month.to_numpy() - 1,
            obdobi=np.where(den.dt.year < 1920, 1, 2),
            rok=np.where(den.dt.year < 1920, den.dt.year, den.dt.year - (den.dt.month < 8)),
            kalrok=den.dt.year.to_numpy(),
        )
        assert t.rok[t.obdobi == 1].nunique() == 15 and t.rok[t.obdobi == 2].nunique() == 15
        out[obl] = t.dropna(subset=["y", "v", "s"]).reset_index(drop=True)
    return out


def probit(X, y, b=None):
    b = np.zeros(X.shape[1]) if b is None else b.copy()
    for _ in range(60):
        eta = np.clip(X @ b, -7, 7)
        p = np.clip(ndtr(eta), 1e-10, 1 - 1e-10)
        f = np.exp(-0.5 * eta**2) / np.sqrt(2 * np.pi)
        w = f * f / (p * (1 - p))
        krok = np.linalg.solve((X * w[:, None]).T @ X + 1e-9 * np.eye(len(b)), X.T @ (f * (y - p) / (p * (1 - p))))
        b += krok
        if np.abs(krok).max() < 1e-7:
            return b
    raise RuntimeError("probit nekonverguje")


def matice(t, pravidlo, y=None):
    mes = t.mesic.to_numpy()
    v, s = t.v.to_numpy(), t.s.to_numpy()
    if pravidlo == "vrstvy":  # plně stratifikované buňky měsíc × včera ve městě × většina stanic
        bunka = mes * 4 + 2 * v.astype(int) + (s >= 0.5)
        sloupce = [(bunka == c).astype(float) for c in np.unique(bunka)]
    else:
        sloupce = [(mes == m).astype(float) for m in range(12)]
        if pravidlo in ("mesto", "plne"):
            sloupce.append(v)
        if pravidlo == "plne":
            sloupce.append(s)
    if y is not None:
        sloupce.append(y)
    return np.column_stack(sloupce)


def rozliseni(t, pravidlo):
    """Pro oba prahy: (probit četnosti výroku, rozlišení d)."""
    t = t[t.stupen.notna()]
    X = matice(t, pravidlo, t.y.to_numpy())
    out = []
    for k in (1, 2):
        vyrok = (t.stupen.to_numpy() >= k).astype(float)
        Xk, yk = X, vyrok
        if pravidlo == "vrstvy":  # buňka, kde je výrok pořád stejný, o rozlišení nic neříká (úplná separace)
            bunky = X[:, :-1]
            podil = (bunky.T @ vyrok) / bunky.sum(axis=0)
            zive = (podil > 0) & (podil < 1)
            radky = bunky[:, zive].any(axis=1)
            Xk, yk = X[radky][:, np.append(zive, True)], vyrok[radky]
        out.append((ndtri(vyrok.mean()), probit(Xk, yk)[-1]))
    return out



def zlepseni(d, q, p):
    """O kolik % sníží výrok ano/ne s rozlišením d a četností q v každé buňce Brierovu chybu pravidla."""
    mrizka = np.linspace(0, 1, 401)
    lo, hi = np.full(401, -12.0), np.full(401, 12.0)
    for _ in range(45):
        t = (lo + hi) / 2
        vic = mrizka * ndtr(d - t) + (1 - mrizka) * ndtr(-t) > q
        lo, hi = np.where(vic, t, lo), np.where(vic, hi, t)
    rozdil = ndtr(d - lo) - ndtr(-lo)
    r = np.interp(p, mrizka, rozdil)
    var = p * (1 - p)
    return 100 * np.sum(var**2 * r**2) / (q * (1 - q)) / var.sum()


def oblast(r, jednotlive, p, cfg):
    """r[obdobi] = rozlišení na obou prazích. Vrací (body období 1, 2), (kontrola 1, 2), překryv, z*."""
    lo = max(r[1][1][0], r[2][1][0])
    hi = min(r[1][0][0], r[2][0][0])
    z = lo + cfg["kde"] * (hi - lo)
    hlavni, kontrola = [], []
    qk = (ndtr(r[1][0][0]) + ndtr(r[2][0][0])) / 2
    for o in (1, 2):
        (z1, d1), (z2, d2) = r[o]
        if cfg["osa"] == "cetnost":
            d = np.interp(ndtr(z), [ndtr(z2), ndtr(z1)], [d2, d1])
        else:
            d = d2 + (d1 - d2) * (z - z2) / (z1 - z2)
        pp = p[o] if cfg["zaklad"] == "vlastni" else p["oba"]
        hlavni.append(zlepseni(d, ndtr(z), pp))
        kontrola.append(zlepseni(d1, qk, pp))
    return hlavni, kontrola, hi - lo, z


def pravdepodobnosti(t, cfg):
    if cfg["zaklad"] == "klima":
        return {"oba": np.array([t.y.mean()])}
    X = matice(t, cfg["pravidlo"])
    y = t.y.to_numpy()
    if cfg["pravidlo"] == "vrstvy":  # nasycený model: četnost v buňce
        p = X @ ((X.T @ y) / X.sum(axis=0))
    else:
        p = ndtr(X @ probit(X, y))
    return {"oba": p, 1: p[t.obdobi.to_numpy() == 1], 2: p[t.obdobi.to_numpy() == 2]}


def spocti(tab, cfg):
    rok = cfg["rok"]
    plne, vynech, podrobne = [], {1: [], 2: []}, {}
    for obl, t in tab.items():
        casti = {o: t[t.obdobi == o] for o in (1, 2)}
        r = {o: rozliseni(casti[o], cfg["pravidlo"]) for o in (1, 2)}
        h, k, prekryv, z = oblast(r, None, pravdepodobnosti(t, cfg), cfg)
        podrobne[obl] = (h, k, prekryv, z, r)
        plne.append((h[1] - h[0], k[1] - k[0]))
        for o in (1, 2):
            radek = []
            for a in sorted(casti[o][rok].unique()):
                bez = t[~((t.obdobi == o) & (t[rok] == a))]
                rr = dict(r)
                rr[o] = rozliseni(casti[o][casti[o][rok] != a], cfg["pravidlo"])
                h2, k2, *_ = oblast(rr, None, pravdepodobnosti(bez, cfg), cfg)
                radek.append((h2[1] - h2[0], k2[1] - k2[0]))
            vynech[o].append(radek)
    odhad = np.mean(plne, axis=0)
    rozptyl, stupne = 0.0, -2
    for o in (1, 2):
        v = np.mean(vynech[o], axis=0)  # roky × (hlavní, kontrola), průměr osmi oblastí
        n = len(v)
        rozptyl = rozptyl + (n - 1) / n * np.sum((v - v.mean(axis=0)) ** 2, axis=0)
        stupne += n
    se = KOREKCE * np.sqrt(rozptyl)
    return odhad, se, stupne, podrobne


def interval(x, se, df, hladina):
    k = student.ppf(0.5 + hladina / 2, df)
    return x - k * se, x + k * se


def zaver(odhad, se, df):
    (h, k), (sh, sk) = odhad, se
    h95, h90, k90 = interval(h, sh, df, 0.95), interval(h, sh, df, 0.90), interval(k, sk, df, 0.90)
    if abs(h - k) > 3:
        return "nerozhodnuto"
    if h95[0] > 0 and h >= 3 and k90[0] > 0:
        return "zlepšila se"
    if -3 < h90[0] and h90[1] < 3 and -3 < k90[0] and k90[1] < 3:
        return "prakticky se nehnula"
    if h95[1] < 0 and h <= -3 and k90[1] < 0:
        return "zhoršila se"
    return "nerozhodnuto"


def radek(jmeno, odhad, se, df):
    (h, k), (sh, sk) = odhad, se
    a, b = interval(h, sh, df, 0.95)
    c, d = interval(h, sh, df, 0.90)
    e, f = interval(k, sk, df, 0.90)
    return (f"{jmeno:34s} hlavní {h:+.2f} (SE {sh:.2f}) 95% [{a:+.2f}; {b:+.2f}] 90% [{c:+.2f}; {d:+.2f}]"
            f" | kontrola {k:+.2f} (SE {sk:.2f}) 90% [{e:+.2f}; {f:+.2f}] | df {df} | {zaver(odhad, se, df)}")


ZAKLAD = dict(pravidlo="plne", zaklad="spolecny", kde=0.5, osa="probit", rok="rok")
VARIANTY = {
    "pravidlo jen měsíc a město": dict(pravidlo="mesto"),
    "pravidlo jen měsíc": dict(pravidlo="mesic"),
    "buňky měsíc×včera×stanice": dict(pravidlo="vrstvy"),
    "pravděpodobnosti vlastního období": dict(zaklad="vlastni"),
    "převod jen na klimatickou četnost": dict(zaklad="klima"),
    "četnost na dolním kraji překryvu": dict(kde=0.0),
    "četnost na horním kraji překryvu": dict(kde=1.0),
    "proložení v četnosti, ne v probitu": dict(osa="cetnost"),
    "vynechávání kalendářních roků": dict(rok="kalrok"),
}


def main():
    data = Path(sys.argv[1]).expanduser()
    druhe, treti, poslano = nacti_cteni(data)
    dest, okoli = nacti_stanice(data)
    cteni = konecne(druhe, treti, poslano, "chybi")
    tab = priprav(cteni, dest, okoli)
    print("čtyři stanice:", okoli)
    print("sporných polí bez programu:", sum(treti[k] != druhe[k] for k in poslano))

    listy = cteni.pivot(index="den", columns="oblast", values="stupen")
    pouz = listy.notna().sum(axis=1) >= 7
    for o, m in ((1, listy.index < "1920"), (2, listy.index >= "1920")):
        print(f"období {o}: listů {m.sum()}, použitelných {pouz[m].mean():.4f}, chybějících polí {listy[m].isna().mean().mean():.4f}")

    odhad, se, df, podrobne = spocti(tab, ZAKLAD)
    print(radek("HLAVNÍ PŘEPOČET", odhad, se, df))
    print("\noblast  období1 období2  rozdíl  kontrola  překryv(z)  d1/d2 obd.1   d1/d2 obd.2   q≥1/q≥2 obd.1  obd.2")
    for obl, (h, k, prekryv, z, r) in podrobne.items():
        print(f"{obl:5s} {h[0]:7.2f} {h[1]:7.2f} {h[1]-h[0]:+7.2f} {k[1]-k[0]:+8.2f} {prekryv:9.2f}    "
              + "   ".join(f"{r[o][0][1]:.2f}/{r[o][1][1]:.2f}" for o in (1, 2)) + "     "
              + "  ".join(f"{ndtr(r[o][0][0]):.3f}/{ndtr(r[o][1][0]):.3f}" for o in (1, 2)))
    bez_was = [v for o, v in podrobne.items() if o != "WAS"]
    print("Washington %+.2f, ostatních sedm %+.2f" % (
        podrobne["WAS"][0][1] - podrobne["WAS"][0][0], np.mean([v[0][1] - v[0][0] for v in bez_was])))

    vse = pd.concat(tab.values())
    for o in (1, 2):
        x = vse[(vse.obdobi == o) & vse.stupen.notna()]
        print(f"období {o}: podíl stupňů " + " ".join(f"{(x.stupen == s).mean():.3f}" for s in (0, 1, 2))
              + "; déšť zítra po stupni " + " ".join(f"{x.y[x.stupen == s].mean():.3f}" for s in (0, 1, 2)))

    # O4: předpovědi přehozené mezi roky (v rámci měsíce)
    rng = np.random.default_rng(1)
    o4 = {1: [], 2: []}
    for _ in range(20):
        body = {1: [], 2: []}
        for obl, t in tab.items():
            m = t.copy()
            m["stupen"] = m.groupby(["obdobi", "mesic"]).stupen.transform(lambda x: rng.permutation(x.to_numpy()))
            r = {o: rozliseni(m[m.obdobi == o], "plne") for o in (1, 2)}
            h = oblast(r, None, pravdepodobnosti(m, ZAKLAD), ZAKLAD)[0]
            for o in (1, 2):
                body[o].append(h[o - 1])
        for o in (1, 2):
            o4[o].append(np.mean(body[o]))
    print("O4 přehozené předpovědi, body (průměr, max z 20):",
          {o: (round(float(np.mean(v)), 3), round(float(np.max(v)), 3)) for o, v in o4.items()})

    if "--varianty" in sys.argv:
        print()
        for jmeno, zmena in VARIANTY.items():
            print(radek(jmeno, *spocti(tab, ZAKLAD | zmena)[:3]))
        for volba in ("druhe", "treti"):
            tt = priprav(konecne(druhe, treti, poslano, volba), dest, okoli)
            print(radek(f"sporná pole = {volba} čtení", *spocti(tt, ZAKLAD)[:3]))
        jen = set(pouz[pouz].index)
        print(radek("jen použitelné listy", *spocti({o: t[t.den.isin(jen)] for o, t in tab.items()}, ZAKLAD)[:3]))


if __name__ == "__main__":
    main()
