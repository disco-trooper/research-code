"""Krok 2: patří TMAX a TMIN ke stejnému dni a změnilo se to v roce 1936?

a) absolutně: TMAX(d) proti odpolednímu (12-16 h místního slunečního času) a TMIN(d) proti rannímu (5-9 h)
   hlášení ISD ze dne d+posun, posun -2..2; roky 1933-34 a 1936-37
b) vzájemně na všech stanicích v SSSR: korelace TMAX(d) s TMIN(d+posun) před a po 1. 1. 1936
c) skok průměrného rozdílu TMAX-TMIN okolo 1. 1. 1936 (roční průměr, všechny dny dohromady)
Vypisuje jen posuny, korelace a roční průměry; nic podle dne v měsíci.
"""
import csv, gzip
from collections import Counter, defaultdict
import numpy as np
from spolecne import *

ROK = np.array([d.year for d in DNY])


def odchylka(x):
    ok = np.isfinite(x)
    j = np.ones(31)
    n = np.convolve(ok, j, "same")
    s = np.convolve(np.where(ok, x, 0), j, "same")
    return np.where(n >= 15, x - s / np.maximum(n, 1), np.nan)


def kor(a, b, L, m):
    """korelace a(d) s b(d+L) pro dny m"""
    i = np.flatnonzero(m)
    i = i[(i + L >= 0) & (i + L < N)]
    u, v = a[i], b[i + L]
    ok = np.isfinite(u) & np.isfinite(v)
    return np.corrcoef(u[ok], v[ok])[0, 1] if ok.sum() >= 150 else np.nan


def isd(w, lon):
    od, ra = defaultdict(list), defaultdict(list)
    for y in (1933, 1934, 1936, 1937):
        p = DATA / "isd" / f"{w}-{y}.gz"
        if not p.exists():
            continue
        for l in gzip.open(p, "rt", errors="replace"):
            t, q = int(l[87:92]), l[92]
            if t == 9999 or q in "2367":
                continue
            c = dt.datetime.strptime(l[15:27], "%Y%m%d%H%M") + dt.timedelta(hours=lon / 15)
            i, h = (c.date() - OD).days, c.hour + c.minute / 60
            if 12 <= h < 16: od[i].append(t / 10)
            if 5 <= h < 9: ra[i].append(t / 10)
    r = np.full((2, N), np.nan)
    for k, s in enumerate((od, ra)):
        for i, v in s.items():
            if 0 <= i < N: r[k, i] = np.mean(v)
    return r


if __name__ == "__main__":
    st = stanice()
    sez = {r["id"]: r["skupina"] for r in csv.DictReader(open(DATA / "seznam_stanic.csv"))}
    obd = {"1933-34": (ROK == 1933) | (ROK == 1934), "1936-37": (ROK == 1936) | (ROK == 1937)}
    POS = range(-2, 3)
    out, vys = [], defaultdict(Counter)
    prum = defaultdict(list)
    for l in open(DATA / "isd_stanice.txt"):
        w, s = l.split()
        x, n, _ = nacti(s)
        o, r = isd(w, st[s][1])
        for pn, m in obd.items():
            for jm, g, h in (("TMAX", x, o), ("TMIN", n, r)):
                k = np.array([kor(odchylka(g), odchylka(h), L, m) for L in POS])
                if np.isnan(k).any():
                    vys[pn, jm]["málo dat"] += 1; continue
                b = POS[int(k.argmax())]
                vys[pn, jm][b] += 1
                prum[pn, jm].append(k)
                out.append([s, sez[s], pn, jm, b, *np.round(k, 3)])
    with open(VYSL / "dny_isd.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow("id skupina obdobi velicina nejlepsi_posun r-2 r-1 r0 r+1 r+2".split()); w.writerows(out)
    print("a) nejlepší posun proti ISD (počet stanic) a průměrná korelace pro posun -2..2")
    for k in sorted(vys):
        print("  ", *k, dict(vys[k]), np.round(np.mean(prum[k], 0), 3))
    print("   odchylné:", [(r[0], r[1], *r[2:5]) for r in out if r[4] != 0])

    print("b) korelace TMAX(d) s TMIN(d+posun), posun -1,0,1; medián stanic")
    ids = [s for s, g in sez.items() if g != "mimo_SSSR"]
    pred, po = ROK < 1936, ROK >= 1936
    kk, dtr = [], []
    for s in ids:
        x, n, _ = nacti(s)
        ax, an = odchylka(x), odchylka(n)
        kk.append([[kor(ax, an, L, m) for L in (-1, 0, 1)] for m in (pred, po)])
        dtr.append([np.nanmean((x - n)[ROK == y]) if np.isfinite((x - n)[ROK == y]).sum() > 292 else np.nan for y in range(1932, 1940)])
    kk, dtr = np.array(kk), np.array(dtr)
    print("   před 1936", np.round(np.nanmedian(kk[:, 0], 0), 3), "| od 1936", np.round(np.nanmedian(kk[:, 1], 0), 3))
    dd = (kk[:, 1, 2] - kk[:, 1, 1]) - (kk[:, 0, 2] - kk[:, 0, 1])
    print("   změna [r(+1)-r(0)] po roce 1936: medián %.3f, 5-95 %% stanic %.3f až %.3f" % (np.nanmedian(dd), *np.nanpercentile(dd, [5, 95])))
    print("   stanice, kde r(+1) nebo r(-1) > r(0): před", int((np.nanmax(kk[:, 0, ::2], 1) > kk[:, 0, 1]).sum()), "od 1936", int((np.nanmax(kk[:, 1, ::2], 1) > kk[:, 1, 1]).sum()), "z", len(ids))
    print("c) průměrný roční rozdíl TMAX-TMIN 1932..1939:", np.round(np.nanmean(dtr, 0), 2))
    zm = np.nanmean(dtr[:, 4:], 1) - np.nanmean(dtr[:, :4], 1)
    for g in ("prumyslova", "odlehla"):
        z = zm[[sez[s] == g for s in ids]]
        print(f"   změna 1936-39 minus 1932-35, {g}: medián {np.nanmedian(z):.2f} °C, |změna|>1 °C u {int((abs(z) > 1).sum())} z {len(z)}")
