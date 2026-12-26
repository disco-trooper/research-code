"""Zkouška: kvalita dat, párování, falešné testy, chyba a simulace.

HLAVNÍ VÝSLEDEK SE TU NEPOČÍTÁ. Skutečný nález hodnoceného auta (`y`) se nikdy nespojí se skutečným
rizikem ani nálezem předchozího auta: F1 bere budoucí auta, F2 riziko podle značky místo nálezu,
F3 předchůdce ze stanice jiného dne a simulace umělý nález.
"""
import json
import os
import sys

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[k] = "1"
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from spolecne import Odhad, kontroly, riziko, serad, sousede, vyber, _sekundy

STUDIE = Path(__file__).resolve().parent.parent
DATA, VYSL = STUDIE / "data", STUDIE / "vysledky"
OUT = {}


def zapis(klic, hodnota):
    OUT[klic] = hodnota
    print(klic, json.dumps(hodnota, ensure_ascii=False, default=float), flush=True)
    VYSL.mkdir(exist_ok=True)
    (VYSL / "zkouska.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=float))


def pracovnich_dnu():
    pevne = {"01-01", "05-01", "05-08", "07-05", "07-06", "09-28", "10-28", "11-17", "12-24", "12-25", "12-26"}
    velikonoce = {"2022-04-15", "2022-04-18", "2023-04-07", "2023-04-10", "2024-03-29", "2024-04-01",
                  "2025-04-18", "2025-04-21"}
    dny = pd.bdate_range("2022-01-01", "2025-12-31").strftime("%Y-%m-%d")
    return sum(x[5:] not in pevne and x not in velikonoce for x in dny)


def soubeh(s):
    """Kolik emisních měření technika zasahuje do jeho technické části u jiného auta, a totéž pro náhodný čas."""
    td, od, do = s.td.to_numpy(), _sekundy(s.od), _sekundy(s.do)
    e = np.flatnonzero(s.em_od.notna() & s.em_do.notna())
    eo, ed = _sekundy(s.em_od.iloc[e]), _sekundy(s.em_do.iloc[e])
    rng = np.random.default_rng(9)
    konec = np.r_[0, np.cumsum(np.bincount(td))]
    poc = {"skutečný čas": 0, "posunutý čas": 0}
    for x, j in enumerate(e):
        r = np.arange(konec[td[j]], konec[td[j] + 1])
        r = r[r != j]
        pos = rng.integers(20, 120) * 60 * rng.choice([-1, 1])
        for k, q in (("skutečný čas", 0), ("posunutý čas", pos)):
            poc[k] += bool(((od[r] < ed[x] + q - 60) & (do[r] > eo[x] + q + 60)).any())
    return {f"emise souběžně s technickou částí jiného auta, {k} %": 100 * v / len(e) for k, v in poc.items()}


def kvalita(d):
    t = d[d.ma_tech]
    p = t[t.druh.eq("Pravidelná") & t.kategorie.isin(["M1", "M1G"])]
    zapis("P1_chybi_%", {s: 100 * t[s].isna().mean() for s in ("technik", "stanice", "od", "do", "druh")}
          | {"registrace (M1)": 100 * (p.registrace.str.len() < 7).mean(), "nájezd (M1)": 100 * p.najezd.isna().mean(),
             "nájezd 0 (M1)": 100 * (p.najezd == 0).mean(), "palivo (M1)": 100 * p.palivo.isna().mean(),
             "konec před začátkem": 100 * (t["do"] < t.od).mean(),
             "začátek v jiný den": 100 * (t.od.dt.strftime("%Y-%m-%d") != t.den).mean()})
    s = serad(d)
    od, do, td = _sekundy(s.od), _sekundy(s.do), s.td.to_numpy()
    sou = td[1:] == td[:-1]
    del_ = (do - od)[s.h.to_numpy()] / 60
    pauza = ((od[1:] - do[:-1]) / 60)[sou]
    emt, tch = s.em_technik.fillna(-1).to_numpy(int), s.technik.to_numpy(int)
    maem = s.em_od.notna().to_numpy() & (emt == tch)
    dv = sou & maem[1:] & maem[:-1]
    em = s.em_od.astype("int64").to_numpy()
    shoda = np.sign(em[1:] - em[:-1])[dv] > 0
    mezera_em = (s.od - s.em_do).dt.total_seconds()[maem] / 60
    zapis("P2_cas", {"sousedních dvojic": int(sou.sum()), "překryv %": 100 * (pauza < 0).mean(),
                     "kratší než 5 min % (M1)": 100 * (del_ < 5).mean(),
                     "délka M1 kvantily 5/25/50/75/95": np.quantile(del_, [.05, .25, .5, .75, .95]).round(1).tolist(),
                     "pauza kvantily 5/25/50/75/95": np.quantile(pauza, [.05, .25, .5, .75, .95]).round(1).tolist(),
                     "pauza do 10 s %": 100 * ((pauza >= 0) & (pauza < 1 / 6)).mean(),
                     "emisní dvojic": int(dv.sum()), "pořadí souhlasí %": 100 * shoda.mean(),
                     "podíl sekund = 0 %": 100 * (od % 60 == 0).mean(),
                     "technická po emisích %": 100 * (mezera_em >= 0).mean(),
                     "podíl technických částí s emisemi v témže protokolu %": 100 * s.em_od.notna().mean()} | soubeh(s))
    # stálost čísla technika
    g = s.groupby(["td"])
    vic = g.stanice.nunique()
    j = np.flatnonzero(sou & (s.stanice.to_numpy()[1:] != s.stanice.to_numpy()[:-1]))
    prekr = np.unique(td[j[od[j + 1] < do[j]]])
    rok = s.den.str[:4]
    dnu = s.groupby([s.technik, rok]).den.nunique().unstack(fill_value=0)
    zpet = {}
    for r in ("2022", "2023", "2024"):
        akt = dnu[dnu[r] >= 5]
        zpet[f"{r}->{int(r) + 1}"] = [len(akt), 100 * float((akt[str(int(r) + 1)] > 0).mean())]
    zapis("P3_technik", {"technikodnů": len(vic), "více stanic %": 100 * (vic > 1).mean(),
                         "překryv na dvou stanicích %": 100 * len(prekr) / len(vic), "návrat čísel": zpet,
                         "aut na technikoden, medián a 99 %": [float(g.size().median()), float(g.size().quantile(.99))]})
    return s


def parovani(s, z, a, b):
    h = s.h.to_numpy()
    od, do = _sekundy(s.od), _sekundy(s.do)
    r = {"dnů": s.den.nunique(), "hodnotitelných M1": int(h.sum())}
    m = h & (a >= 0)
    r["má vlastní předchozí %"] = 100 * m.sum() / h.sum()
    r["předchozí je opakovaná %"] = 100 * (s.druh.to_numpy()[a[m]] == "Opakovaná").mean()
    r["předchozí není M1 %"] = 100 * (~np.isin(s.kategorie.to_numpy()[a[m]].astype(str), ["M1", "M1G"])).mean()
    r["má kolegovo předchozí %"] = 100 * (h & (b >= 0)).sum() / h.sum()
    v = vyber(s, a, b)
    r["vybráno"] = int(v.sum())
    r["vybráno %"] = 100 * v.sum() / h.sum()
    r["pauza vlastní / kolega, medián min"] = [float(np.median((od - do[x])[v])) / 60 for x in (a, b)]
    par = s.vozidlo.to_numpy()
    r["stejná značka a model vlastní / kolega %"] = [100 * float((par[x] == par)[m & (b >= 0)].mean()) for x in (a, b)]
    r["stejný park vlastní / kolega %"] = [100 * float((s.park.to_numpy()[x] == s.park.to_numpy())[m & (b >= 0)].mean())
                                           for x in (a, b)]
    r["riziko: vybraná / ostatní"] = [float(z[v].mean()), float(z[h & ~v].mean())]
    k = m & (b >= 0) & h[a] & h[b]
    r["korelace rizik vlastní / kolega"] = [float(np.corrcoef(z[k], z[x[k]])[0, 1]) for x in (a, b)]
    zapis("parovani", r)
    return v


def rozptyl(s, z, m):
    """Denní výkyv technika a stanice ze zbytků aut aspoň tři místa (u kolegů dvě hodiny) od sebe."""
    h = s.h.to_numpy()
    e = np.where(h, s.nalez.to_numpy() - np.nan_to_num(z) - m, np.nan)
    e -= np.nanmean(e)
    td, od, sd, tech = s.td.to_numpy(), _sekundy(s.od), s.sd.to_numpy(), s.technik.to_numpy(int)
    sou, poc = 0.0, 0
    for k in range(3, 12):
        x = (td[k:] == td[:-k]) & ~np.isnan(e[k:] * e[:-k])
        sou, poc = sou + (e[k:] * e[:-k])[x].sum(), poc + x.sum()
    rng = np.random.default_rng(3)
    por = np.argsort(sd, kind="stable")
    zac, poc_sd = np.searchsorted(sd[por], np.arange(sd.max() + 1)), np.bincount(sd)
    ss = []
    for _ in range(20):
        j = por[zac[sd] + (rng.random(len(s)) * poc_sd[sd]).astype(int)]
        x = (tech[j] != tech) & (np.abs(od - od[j]) > 7200) & ~np.isnan(e * e[j])
        ss.append((e * e[j])[x].mean())
    vt, vs = sou / poc, float(np.mean(ss))
    r = {"sd technikoden celkem (body)": 100 * np.sqrt(max(vt, 0)), "z toho stanice a den": 100 * np.sqrt(max(vs, 0))}
    zapis("rozptyl", r)
    return np.sqrt(max(vt - max(vs, 0), 0)), np.sqrt(max(vs, 0))


# --- zakrytí: předchůdci ze stanice jiného dne ---
def cizi(f, rng):
    """Pro každé hodnocené auto řádek dárce v `f` z jiné stanice a jiného dne, blok po bloku ve stejném pořadí."""
    por = np.lexsort((f.od.to_numpy(), f.sd.to_numpy()))
    u, zac, n = np.unique(f.sd.to_numpy()[por], return_index=True, return_counts=True)
    den, sta = f.den.to_numpy()[por][zac], f.stanice.to_numpy(int)[por][zac]
    r = np.empty(len(u), int)
    r[np.argsort(n + rng.random(len(u)), kind="stable")] = np.arange(len(u))
    zpet = np.argsort(r)
    c = np.full(len(u), -1)
    chybi = np.arange(len(u))
    while len(chybi):
        k = zpet[(r[chybi] + rng.integers(1, 200, len(chybi)) * rng.choice([-1, 1], len(chybi))) % len(u)]
        ok = (den[k] != den[chybi]) & (sta[k] != sta[chybi])
        c[chybi[ok]] = k[ok]
        chybi = chybi[~ok]
    blok = np.repeat(np.arange(len(u)), n)
    k = np.arange(len(por)) - zac[blok]
    darce = np.empty(len(f), int)
    darce[por] = por[zac[c[blok]] + (k * n[c[blok]] // n[blok])]
    return darce


G = {}


def _f3(semena):
    o, y, dd, zz, f = G["o"], G["y"], G["D"], G["Z"], G["f"]
    r = []
    for s in semena:
        rng = np.random.default_rng([31, s])
        k = cizi(f, rng)
        d, z = dd[k], zz[k]
        zt = o.ocisti(z)
        rad = list(o.spocti(100 * y, d, z, zt)[:2])
        for uc in (0.02, 0.005):
            y2 = np.where((y == 0) & (d[:, 0] == 1) & (rng.random(len(y)) < uc / (1 - y.mean())), 1.0, y)
            rad.append(o.spocti(100 * y2, d, z, zt)[0])
        r.append(rad)
    return r


def _sim(semena):
    """Umělý nález pro všechna auta ve skutečném pořadí: β vlastní předchozí, γ společný vliv fronty."""
    g = G
    r = []
    for s in semena:
        for sc, (beta, gama) in enumerate(((0.0, 0.01), (0.02, 0.01))):
            rng = np.random.default_rng([77, s, sc])
            p = g["p"] + rng.normal(0, g["st"], g["ntd"])[g["td"]] + rng.normal(0, g["ss"], g["nsd"])[g["sd"]]
            u = rng.random(len(p))
            y = np.zeros(len(p))
            for idx in g["urovne"]:
                a, b = g["a"][idx], g["b"][idx]
                q = p[idx] + (beta + gama) * np.where(a >= 0, y[a], 0) + gama * np.where(b >= 0, y[b], 0)
                y[idx] = u[idx] < q
            i = g["i"]
            # nález nemůže mít pravděpodobnost mimo 0–1, takže skutečně vložený účinek je menší než β
            zb = p[i] + gama * y[g["b"][i]]
            zv = p[i] + gama * y[g["a"][i]]
            rez = lambda x: np.clip(x, 0, 1)
            pravda = 100 * (rez(zb + beta + gama) - rez(zb) - rez(zv + gama) + rez(zv)).mean()
            d = np.column_stack([y[g["a"][i]], y[g["b"][i]]])
            de, se, _, _ = g["o"].spocti(100 * y[i], d, None, g["zt"])
            ols = g["o"].spocti(100 * y[i], d, d)[2:]
            r.append([sc, de, se, *ols, pravda])
    return r


def soubezne(fce, n, kus):
    casti = [list(range(k, min(k + kus, n))) for k in range(0, n, kus)]
    v = []
    with get_context("fork").Pool(4) as pool:
        for i, c in enumerate(pool.imap_unordered(fce, casti), 1):
            v += c
            if i % max(1, len(casti) // 10) == 0:
                print(f"  {fce.__name__} {i}/{len(casti)}", flush=True)
                np.save(DATA / f"prubeh{fce.__name__}.npy", np.array(v))
    return np.array(v)


def main():
    n_f3, n_sim = (40, 40) if "--rychle" in sys.argv else (400, 1600)
    d = pd.read_parquet(DATA / "zkouska.parquet")
    print("druhy", d.druh.value_counts().to_dict(), "rozsah", d.rozsah.value_counts().to_dict(),
          "kategorie", d.kategorie.value_counts().head(6).to_dict())
    print("závady v technické části / v celkovém seznamu", int((d.zavad_v_casti > 0).sum()), int((d.zavad > 0).sum()))
    s_vse = kvalita(d)
    uc, s = s_vse[s_vse.ucici], serad(d[~d.ucici])
    n_dnu = int((s.den.value_counts() > 1000).sum())  # svátky nepočítat
    n_cel = pracovnich_dnu() - 57  # 3 z 60 vylosovaných dnů jsou svátky
    z, m = riziko(uc, s)
    h = s.h.to_numpy()
    from sklearn.metrics import roc_auc_score
    kal = np.polyfit(z[h], s.nalez[h], 1)[0]
    p = d[d.ma_tech & d.druh.eq("Pravidelná") & d.kategorie.isin(["M1", "M1G"])]
    zapis("podíl se závadou a s vážnou závadou podle roku (celostátně) %",
          {r: [100 * (q.zavad > 0).mean(), 100 * (q.vaznych > 0).mean()] for r, q in p.groupby(p.den.str[:4])})
    zapis("riziko", {"podíl se závadou %": 100 * s.nalez[h].mean(), "AUC": roc_auc_score(s.nalez[h], z[h]),
                     "sklon kalibrace": kal, "sd rizika (body)": 100 * z[h].std(), "sd rizika značky (body)": 100 * m[h].std(),
                     "sklon kalibrace se značkou": np.polyfit((z + m)[h], s.nalez[h], 1)[0]})
    a, b = sousede(s)
    v = parovani(s, z, a, b)
    st, ss = rozptyl(s, z, m)
    nal = s.nalez.to_numpy()

    # F2: riziko podle značky (bez nálezu) se skutečnými předchůdci
    i = np.flatnonzero(v)
    f = s.iloc[i]
    o2 = Odhad(f.td, f.stanice, kontroly(f, z[i]))
    D, Z = np.column_stack([nal[a[i]], nal[b[i]]]), np.column_stack([z[a[i]], z[b[i]]])
    g = f.stanice.nunique()

    def test(r):
        return {"odhad": r[0], "chyba": r[1], "p": float(2 * stats.t.sf(abs(r[0] / r[1]), g - 1)), "vlastní, kolega": r[2:]}

    zapis("F2", test(o2.spocti(100 * m[i], D, Z)))

    # F1: budoucí auta, skutečný nález
    a1, b1 = sousede(s, dopredu=True)
    i1 = np.flatnonzero(vyber(s, a1, b1, dopredu=True))
    f1 = s.iloc[i1]
    o1 = Odhad(f1.td, f1.stanice, kontroly(f1, z[i1], m[i1]))
    zapis("F1", {"aut": len(i1)} | test(o1.spocti(100 * nal[i1], np.column_stack([nal[a1[i1]], nal[b1[i1]]]),
                                                  np.column_stack([z[a1[i1]], z[b1[i1]]]))))

    # F3 a síla: předchůdci z jiného dne
    o = Odhad(f.td, f.stanice, kontroly(f, z[i], m[i]))
    G.update(o=o, y=nal[i], D=D, Z=Z, f=f.reset_index(drop=True))
    r = soubezne(_f3, n_f3, 10)
    sd = r[:, 0].std(ddof=1)
    skala = np.sqrt(n_dnu / n_cel)
    se_cel = sd * skala
    zapis("F3", {"opakování": len(r), "průměr": r[:, 0].mean(), "sd": sd, "průměrná chyba podle stanic": r[:, 1].mean(),
                 "zamítnuto % (5% test)": 100 * (np.abs(r[:, 0] / r[:, 1]) > stats.t.ppf(.975, g - 1)).mean()})
    P8 = {}
    for k, uc_ in ((2, 2.0), (3, 0.5)):
        cele = r[:, k].mean() + (r[:, k] - r[:, k].mean()) * skala
        P8[f"vloženo {uc_}"] = {"nalezeno průměrně": r[:, k].mean(), "najde se % při chybě celého období":
                               100 * (np.abs(cele / se_cel) > 1.96).mean()}
    zapis("P4_P8", {"dnů zkoušky": n_dnu, "dnů celkem": n_cel, "chyba celého období": se_cel,
                    "zjistitelný účinek 80 %": 2.8 * se_cel,
                    "potvrzení zanedbatelnosti při nule %": 100 * max(0, 2 * stats.norm.cdf(.5 / se_cel - 1.645) - 1)} | P8)
    # škálování s počtem dnů
    dny = np.array(sorted(s.den.unique()))
    sk = {}
    for nd in (10, 20):
        x = np.isin(f.den.to_numpy(), np.random.default_rng(5).permutation(dny)[:nd])
        ff = f[x].reset_index(drop=True)
        G.update(o=Odhad(ff.td, ff.stanice, kontroly(ff, z[i][x], m[i][x])), y=nal[i][x], D=D[x], Z=Z[x], f=ff)
        sk[nd] = soubezne(_f3, n_f3 // 2, 10)[:, 0].std(ddof=1) * np.sqrt(nd / n_cel)
    zapis("chyba celého období odhadnutá z 10 / 20 dnů", sk)

    # P5: umělý nález ve skutečném pořadí
    uroven = np.zeros(len(s), int)
    for j in np.argsort(_sekundy(s.od), kind="stable"):
        uroven[j] = 1 + max(uroven[a[j]] if a[j] >= 0 else -1, uroven[b[j]] if b[j] >= 0 else -1)
    urovne = [np.flatnonzero(uroven == k) for k in range(uroven.max() + 1)]
    p = np.where(h, np.nan_to_num(z) + m, nal[h].mean())
    G.clear()
    G.update(p=p, st=st, ss=ss, td=s.td.to_numpy(), sd=s.sd.to_numpy(), ntd=s.td.max() + 1, nsd=s.sd.max() + 1,
             a=a, b=b, i=i, urovne=urovne, o=o, zt=o.ocisti(Z))
    r = soubezne(_sim, n_sim, 10)
    P5 = {}
    for sc, pravda in ((0, 0.0), (1, 2.0)):
        x = r[r[:, 0] == sc]
        P5[f"vloženo {pravda}"] = {
            "zkreslení": x[:, 1].mean() - pravda, "chyba simulace": x[:, 1].std(ddof=1) / np.sqrt(len(x)),
            "sd": x[:, 1].std(ddof=1), "pokrytí 95 % intervalu": 100 * (np.abs(x[:, 1] - pravda) < stats.t.ppf(.975, g - 1) * x[:, 2]).mean(),
            "skutečně vložený účinek po oříznutí na 0–1": x[:, 5].mean(),
            "zkreslení proti skutečně vloženému": (x[:, 1] - x[:, 5]).mean(),
            "pokrytí skutečně vloženého": 100 * (np.abs(x[:, 1] - x[:, 5]) < stats.t.ppf(.975, g - 1) * x[:, 2]).mean(),
            "přímé porovnání nálezů: vlastní, kolega": x[:, 3:5].mean(0).tolist()}
    zapis("P5", P5)
    # pro P4 rozhoduje větší ze dvou odhadů chyby
    se = max(se_cel, max(v["sd"] for v in P5.values()) * skala)
    zapis("P4_rozhodující", {"chyba celého období": se, "zjistitelný účinek 80 %": 2.8 * se,
                             "síla pro 0,5 bodu %": 100 * stats.norm.sf(1.96 - .5 / se), "síla pro 2 body %": 100 * stats.norm.sf(1.96 - 2 / se),
                             "potvrzení zanedbatelnosti při nule %": 100 * (2 * stats.norm.cdf(.5 / se - 1.645) - 1)})


if __name__ == "__main__":
    main()
