"""Po porovnání s VYSLEDEK.md: čím se vysvětlí rozdíly. Hlavní číslo přepočtu nemění.

Spuštění jako prepocet.py (argument: složka s daty).
"""

import sys
from pathlib import Path

import numpy as np

import prepocet as q

data = Path(sys.argv[1]).expanduser()
h = q.two_countries(q.complete(q.select_hicp(q.load(data / q.HICP_FILE, "coicop", "INX_A_AVG", r"CP\d{4}"))))
p = q.two_countries(q.complete(q.select_ppi(q.load(data / q.PPI_FILE, "nace_r2", "I21", r"[BCDE]\d{4}")), first=2000))
t1, t2 = q.transitions(h, [1996, 2005, 2015, 2025]), q.transitions(p, [2000, 2012, 2025])

# 1. interval jednotlivých sad: skupiny jen té sady / všech 15 společných; průměry zemí přepočítané / pevné
union = sorted({q.group_of(i) for t in (t1, t2) for i in t[0][0].index})
for name, t in (("hicp", t1), ("ppi", t2)):
    S, total = q.estimate(t)
    own = sorted({q.group_of(i) for i in total.index})
    d = [(q.demean(a), q.demean(b)) for a, b in t]
    for gname, groups in (("skupiny sady", own), ("společné skupiny", union)):
        for label, src, f in (("přepočítané", t, q.demean), ("pevné", d, lambda x: x)):
            reps = np.array(
                [q.estimate(q.drop_items(src, [i for i in total.index if q.group_of(i) == g]), f)[0] for g in groups]
            )
            se = np.sqrt((len(reps) - 1) / len(reps) * ((reps - reps.mean()) ** 2).sum())
            print(f"{name} {gname}, průměry {label}: {S - q.MULT * se:.3f} až {S + q.MULT * se:.3f}")
# 3. bez pěti nejsilnějších, když se průměry zemí po vynechání nepřepočítají
cut = []
for t in (t1, t2):
    total = q.estimate(t)[1]
    cut.append(q.estimate(q.drop_items([(q.demean(a), q.demean(b)) for a, b in t], q.top5(total)), lambda x: x)[0])
print(f"bez top5, pevné průměry: {cut[0]:.3f}, {cut[1]:.3f}, celek {q.combined(*cut):.3f}")

# 4. chyba předpovědi přes všechny buňky země x položka (odmocnina, % ročně)
for name, t in (("hicp", t1), ("ppi", t2)):
    errs = []
    for past, future in t:
        x, y = q.demean(past).to_numpy(), q.demean(future).to_numpy()
        pred = (np.nansum(x, axis=1)[:, None] - np.nan_to_num(x)) / ((~np.isnan(x)).sum(axis=1)[:, None] - 1)
        pred = np.where(np.isnan(x), np.nan, pred)
        errs.append(np.stack([y - k * pred for k in (1.0, 0.0, 0.5)]).reshape(3, -1))
    print(name, "trvá / zastaví / napůl:", (np.sqrt(np.nanmean(np.concatenate(errs, 1) ** 2, 1)) * 100).round(2))

print("oborů SE:", (p.index.get_level_values("geo") == "SE").sum())
