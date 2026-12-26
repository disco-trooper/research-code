"""Hlavní výpočet podle PLAN.md. Na skutečných datech se smí spustit jen po schválení plánu.

    python kod/hlavni.py --umela            zkouška na umělých datech se známou pravdou
    python kod/hlavni.py --data CESTA       skutečná data; vyžaduje soubor vysledky/SCHVALENO.txt
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from spolecne import Odhad, kontroly, riziko, serad, sousede, vyber, zaver

STUDIE = Path(__file__).resolve().parent.parent
VYSL = STUDIE / "vysledky"


def spocti(uc, d, **vyber_kw):
    """uc = dny jen pro odhad rizika, d = hodnocené dny (surové řádky z nacti.py)."""
    uc, d = serad(uc), serad(d)
    if set(uc.den) & set(d.den):
        raise ValueError("dny pro odhad rizika se překrývají s hodnocenými")
    z, m = riziko(uc, d)
    a, b = sousede(d)
    i = np.flatnonzero(vyber(d, a, b, **vyber_kw))
    f, y = d.iloc[i], d.nalez.to_numpy()
    o = Odhad(f.td, f.stanice, kontroly(f, z[i], m[i]))
    delta, se, vl, ko = o.spocti(100 * y[i], np.column_stack([y[a[i]], y[b[i]]]), np.column_stack([z[a[i]], z[b[i]]]))
    return zaver(delta, se, f.stanice.nunique() - 1) | {"vlastní": vl, "kolega": ko, "aut": len(i),
                                                      "stanic": int(f.stanice.nunique()), "dnů": int(f.den.nunique())}


def umela(vlastni, fronta, semeno, dnu=60, stanic=60):
    """Umělé STK: technici s denním výkyvem přísnosti, shluky podobných aut a známý vliv předchozího auta."""
    rng = np.random.default_rng(semeno)
    r = []
    for den in range(dnu):
        datum = pd.Timestamp("2030-01-01") + pd.Timedelta(days=den)
        for s in range(stanic):
            vykyv_s, posledni = rng.normal(0, .12), []  # (konec, technik, nález)
            fronta_t = [[8 * 60 + rng.uniform(0, 40), s * 4 + k, rng.normal(0, .12), None] for k in range(4)]
            podobne = 0.0
            while fronta_t:
                fronta_t.sort(key=lambda x: x[0])
                t = fronta_t[0]
                if t[0] > 16 * 60:
                    fronta_t.pop(0)
                    continue
                zac, konec = t[0], t[0] + rng.uniform(20, 32)
                podobne = .5 * podobne + rng.normal(0, 3)
                stari = float(np.clip(12 + podobne + rng.normal(0, 5), 1, 40))
                znacka = int(rng.integers(0, 12))
                ko = max((x for x in posledni if x[1] != t[1] and x[0] <= zac), default=None)
                p = (.1 + .025 * stari + (znacka - 5.5) * .012 + vykyv_s + t[2]
                     + (vlastni + fronta) * (t[3] or 0) + fronta * (ko[2] if ko else 0))
                nalez = int(rng.random() < p)
                cas = lambda minut: (datum + pd.Timedelta(minutes=minut)).floor("s")
                r.append((datum.strftime("%Y-%m-%d"), s, t[1], cas(zac), cas(konec), znacka,
                          (datum - pd.Timedelta(days=365.25 * stari)).strftime("%Y-%m"),
                          stari * 13000 * rng.uniform(.6, 1.4) + 1, nalez))
                posledni.append((konec, t[1], nalez))
                t[0], t[3] = konec + rng.exponential(6), nalez
    d = pd.DataFrame(r, columns=["den", "stanice", "technik", "od", "do", "znacka", "registrace", "najezd", "zavad"])
    d["model"] = d["znacka"] = d.znacka.map("Z{}".format)
    d["auto"] = np.arange(len(d))
    return d.assign(ma_tech=True, druh="Pravidelná", rozsah="Plný", kategorie="M1", palivo=None)


def zkus_umela(opakovani):
    """Průměr přes opakování musí vrátit vloženou pravdu a společný vliv fronty se musí odečíst."""
    ok = True
    for vlastni, fronta in ((0, 0), (0, .04), (.06, .02), (-.06, 0)):
        v = []
        for s in range(opakovani):
            d = umela(vlastni, fronta, s)
            dny = np.sort(d.den.unique())
            je = d.den.isin(dny[:20])
            v.append(spocti(d[je], d[~je]))
        x = np.array([q["delta"] for q in v])
        chyba = x.std(ddof=1) / np.sqrt(len(x))
        pokryto = np.mean([abs(q["delta"] - 100 * vlastni) < 1.97 * q["chyba"] for q in v])
        dobre = abs(x.mean() - 100 * vlastni) < 3 * chyba and pokryto >= .8
        ok &= dobre
        print(f"vloženo {100 * vlastni:+.0f}, fronta {100 * fronta:.0f}: δ {x.mean():+.2f} ± {chyba:.2f}, "
              f"chyba odhadu {np.mean([q['chyba'] for q in v]):.2f} proti sd {x.std(ddof=1):.2f}, "
              f"pokrytí {100 * pokryto:.0f} % {'OK' if dobre else 'CHYBA'}", flush=True)
    for delta, se, cekam in ((1.0, .15, "předchozí auto téhož technika mění nález"), (.25, .1, "vliv existuje, ale je zanedbatelný"),
                             (.05, .15, "vliv je zanedbatelný"), (.4, .25, "nerozhodnuto")):
        t = zaver(delta, se, 300)["zaver"]
        ok &= t == cekam
        print("tabulka závěrů:", t, "OK" if t == cekam else "CHYBA")
    if not ok:
        raise SystemExit("zkouška na umělých datech neprošla")


def main():
    p = argparse.ArgumentParser()
    s = p.add_mutually_exclusive_group(required=True)
    s.add_argument("--umela", action="store_true")
    s.add_argument("--data", type=Path, help="parquet se sloupcem ucici (dny jen pro odhad rizika)")
    p.add_argument("--opakovani", type=int, default=30)
    a = p.parse_args()
    if a.umela:
        return zkus_umela(a.opakovani)
    if not (VYSL / "SCHVALENO.txt").exists():
        raise SystemExit("Chybí vysledky/SCHVALENO.txt: hlavní výpočet zatím nikdo neschválil.")
    d = pd.read_parquet(a.data)
    v = spocti(d[d.ucici], d[~d.ucici])
    (VYSL / "hlavni.json").write_text(json.dumps(v, ensure_ascii=False, indent=1, default=float))
    print(json.dumps(v, ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main()
