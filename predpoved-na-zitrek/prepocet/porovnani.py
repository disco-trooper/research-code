"""Porovnání po zveřejnění vlastního čísla: čtení pole po poli, tvrzení VYSLEDEK.md a rozklad rozdílu.

Spuštění: nice -n 15 uv run --no-project --with numpy,scipy,pandas python porovnani.py <data>
"""

import sys
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import ndtr

import prepocet as P

# výběr stanic z programu autora (kod/meritko.py), pět samostatných proměnných
ST = {"Lyn": "USC00445121", "Har": "USC00363711", "Cle": "USC00331662", "Tol": "USC00338366", "Buf": "USC00301010",
      "Col": "USC00331778", "Was": "USW00093725", "Phi": "USW00013779", "Bin": "USC00304844"}
ZAPAD = {"WAS": "Lyn Har Cle Tol", "MD": "Lyn Har Cle Tol", "NJ": "Was Har Cle Tol", "EPA": "Was Har Cle Tol",
         "ENY": "Was Har Buf Cle", "WNY": "Cle Tol Col Bin", "VA": "Cle Tol Col Har", "OH": "Tol Col Buf Lyn"}

data = Path(sys.argv[1]).expanduser()
druhe, treti, poslano = P.nacti_cteni(data)
dest, okoli = P.nacti_stanice(data)
a = pd.read_csv(Path(__file__).parent.parent / "vysledky" / "cteni-ostre.csv.gz", dtype=str, keep_default_na=False)
assert len(a) == 84360

# 1. konečné čtení
moje = P.konecne(druhe, treti, poslano, "chybi")
m = a.merge(moje, on=["den", "oblast"], validate="1:1")
jeho = m.konecne.map({"0": 0.0, "1": 1.0, "2": 2.0, "": np.nan, "9": np.nan})
assert jeho.notna().sum() > 0 and set(m.konecne) <= {"0", "1", "2", "9", ""}
ruzne = ~((jeho == m.stupen) | (jeho.isna() & m.stupen.isna()))
sporne = pd.Series([(d, o) in poslano and treti[d, o] != druhe[d, o] for d, o in zip(m.den, m.oblast)])
print("konečné čtení: liší se", int(ruzne.sum()), "polí, z toho mimo sporná", int((ruzne & ~sporne).sum()))
print("  ze sporných", int(sporne.sum()), "má autor: program=druhé", int((sporne & (m.konecne == m.druhe) & (m.konecne != "")).sum()),
      ", program=třetí", int((sporne & (m.konecne == m.treti) & (m.konecne != "")).sum()), ", chybí", int((sporne & (m.konecne == "")).sum()))

# 2. tvrzení VYSLEDEK.md o čtení
platne = lambda s: s.isin(["0", "1", "2"])
for o in "12":
    x = a[a.obdobi == o]
    pouz = platne(x.konecne).groupby(x.den).sum() >= 7
    oba = x.program.isin(["0", "1", "2"]) & x.druhe.isin(["0", "1", "2"])
    shoda = ((x.program[oba] == "0") == (x.druhe[oba] == "0")).mean()
    jedno = ((x.program.isin(["", "9"])) ^ (x.druhe.isin(["", "9"]))).mean()
    k = x[x.kontrolni == "1"]
    print(f"období {o}: použitelné {pouz.mean():.2%}, shoda program–model {shoda:.2%}, jen jedno z prvních dvou {jedno:.2%}, "
          f"po třetím chybí {1 - platne(x.konecne).mean():.2%}, kontrolních {len(k)}, chyb ano/ne {((k.treti == '0') != (k.konecne == '0')).sum()}, "
          f"chyb na tři stupně {(k.treti != k.konecne).sum()}")
proti = platne(a.konecne) & (a.konecne == a.druhe) & (a.konecne == a.treti) & (a.program != a.konecne)
print("pole stojící jen na dvou modelech Claude proti programu:", int(proti.sum()), f"({proti.mean():.1%} z {len(a)})")

# 3. rozklad rozdílu
autor = m[["den", "oblast"]].assign(stupen=jeho)
tab_moje = P.priprav(moje, dest, okoli)
tab_autor = P.priprav(autor, dest, okoli)
print()
print(P.radek("moje čtení, moje stanice", *P.spocti(tab_moje, P.ZAKLAD)[:3]))
print(P.radek("jeho čtení, moje stanice", *P.spocti(tab_autor, P.ZAKLAD)[:3]))


def matice_autor(t, pravidlo, y=None):
    sloupce = [(t.mesic.to_numpy() == k).astype(float) for k in range(12)]
    sloupce += [t[c].to_numpy() for c in ["v", "z0", "z1", "z2", "z3"]]
    if y is not None:
        sloupce.append(y)
    return np.column_stack(sloupce)


def stanice_autora(tab):
    out = {}
    for obl, t in tab.items():
        vcera = pd.to_datetime(t.den, format="%Y%m%d") - timedelta(days=1)
        sloupce = {}
        for i, z in enumerate(ZAPAD[obl].split()):
            r = dest[ST[z]]
            sloupce[f"z{i}"] = r.reindex(vcera).fillna(r.loc["1896-01-01":"1941-07-31"].mean()).to_numpy()
        out[obl] = t.assign(**sloupce)
    return out


P.matice = matice_autor
tab_oboje = stanice_autora(tab_autor)
odhad, se, df, podrobne = P.spocti(tab_oboje, P.ZAKLAD)
print(P.radek("jeho čtení, jeho stanice", odhad, se, df))
print("období 1 a 2 po oblastech:", {o: (round(v[0][0], 2), round(v[0][1], 2)) for o, v in podrobne.items()})

# 4. jen „déšť bez výhrady“ (popisné číslo −0,8)
vysl = []
for obl, t in tab_oboje.items():
    r = {o: P.rozliseni(t[t.obdobi == o], "plne") for o in (1, 2)}
    q = np.mean([ndtr(r[o][1][0]) for o in (1, 2)])
    p = P.pravdepodobnosti(t, P.ZAKLAD)["oba"]
    vysl.append(P.zlepseni(r[2][1][1], q, p) - P.zlepseni(r[1][1][1], q, p))
print(f"jen déšť bez výhrady: {np.mean(vysl):+.2f}")
