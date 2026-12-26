"""Pět testů z TESTY.md. Vlastní čtení i výpočet; od autora jen seznam služeb.
nice -n 15 uv run --no-project --with numpy --with pandas python vysledky/oponentura-vysledku/testy.py <složka data>"""
import gzip, io, pathlib, re, sys
import numpy as np, pandas as pd

DATA = pathlib.Path(sys.argv[1]).expanduser()
KOD = pathlib.Path(__file__).resolve().parents[2] / "kod" / "data.py"
SLUZBY = set(re.search(r'SLUZBY = \((.*?)\)\.split', KOD.read_text(), re.S).group(1).replace('"', " ").split())
K, W = 2.51, np.array([.753, .247])
SPOL = {"C10": "CP01", "C11": "CP02", "C12": "CP02", "C13": "CP03", "C14": "CP03", "C15": "CP03", "C27": "CP05",
        "C31": "CP05", "C29": "CP07", "C30": "CP07", "C18": "CP09", "C32": "CP09"}
STAT = r"^CP(02|0441|0442|0443|073|10|124)"


def cti(jm, jednotka, vzor, ven, zeme):
    r = gzip.decompress((DATA / f"{jm}.tsv.gz").read_bytes()).decode().splitlines()
    hl = r[0].split("\t"); dim = hl[0].split("\\")[0].split(","); roky = [int(x) for x in hl[1:]]
    o = {}
    for l in r[1:]:
        c = l.split("\t"); k = dict(zip(dim, c[0].split(",")))
        p = k.get("coicop") or k.get("nace_r2"); g = k["geo"]
        if k["unit"] != jednotka or not re.match(vzor, p) or re.match(ven, p) or not zeme(g):
            continue
        h = [re.match(r"\s*(-?[\d.]+)", x) for x in c[1:]]
        assert (g, p) not in o
        o[g, p] = pd.Series([float(x[1]) if x else np.nan for x in h], roky)
    return pd.DataFrame(o)


def uplne(D, od, do):
    D = D.loc[od:do]
    D = D.loc[:, (D > 1).all()]
    n = D.columns.get_level_values(1).value_counts()
    return np.log(D.loc[:, D.columns.get_level_values(1).map(n) >= 2])


def tempo(L, a, b):
    """a, b = seznamy let; % ročně proti průměru země; tabulka země x položka"""
    t = (L.loc[b].mean() - L.loc[a].mean()) / (np.mean(b) - np.mean(a)) * 100
    t = t.unstack()
    return t.sub(t.mean(axis=1), axis=0)


def sk(p):
    return p[:4] if p.startswith("CP") else SPOL.get(p[:3], p[:3])


def cv(P, F, uprav=lambda x: x):
    """čitatel a jmenovatel po položkách, dvojice různých zemí; uprav = úprava minulého tempa v zemi A"""
    c, v = {}, {}
    for p in P.columns:
        x = P[p].dropna(); f = F[p][x.index]; a = uprav(x); n = len(x) * (len(x) - 1)
        c[p] = (a.sum() * f.sum() - (a * f).sum()) / n
        v[p] = (a.sum() * x.sum() - (a * x).sum()) / n
    return pd.DataFrame({"c": c, "v": v})


def secti(casti):
    return pd.concat(casti).groupby(level=0).sum()


def pomer(T, ven=()):
    T = T[~T.index.isin(ven)]
    g = T.groupby(sk).sum(); s = T.sum()
    return s.c / s.v, (s.c - g.c) / (s.v - g.v)


def interval(tab, w=W, ven=((), ())):
    """vážené S, dolní a horní mez"""
    r = [pomer(t, x) for t, x in zip(tab, ven)]
    jm = sorted(set().union(*(j.index for _, j in r)))
    S = sum(a * s for a, (s, _) in zip(w, r)); J = sum(a * j.reindex(jm).fillna(s) for a, (s, j) in zip(w, r))
    e = np.sqrt((len(jm) - 1) / len(jm) * ((J - J.mean()) ** 2).sum())
    return S, S - K * e, S + K * e


def pis(jm, x): print(f"{jm:58s} {x[0]:6.3f}  [{x[1]:6.3f}; {x[2]:6.3f}]")


H = uplne(cti("prc_hicp_aind", "INX_A_AVG", r"CP\d{4}$", r"CP(06|045|0722|08|091)", lambda g: not re.match("EU|EA|EEA|TR", g)), 1996, 2025)
V = uplne(cti("sts_inppd_a", "I21", r"C\d{4}$", r"C(19|20|21|24|26|3250)", lambda g: g in ("DE", "FR", "IT", "SE")), 2000, 2025)
print("zemí a položek:", [(D.columns.get_level_values(0).nunique(), D.columns.get_level_values(1).nunique()) for D in (H, V)])


def bez(L, m): return L.loc[:, [not m(p) for p in L.columns.get_level_values(1)]]
def temp_h(L, konec=2025):
    h = [1996, 2005, 2015, konec]; return [tempo(L, [a], [b]) for a, b in zip(h, h[1:])]
def temp_v(L, konec=2025): return [tempo(L, [2000], [2012]), tempo(L, [2012], [konec])]
def tab(T, u=lambda x: x): return secti([cv(a, b, u) for a, b in zip(T, T[1:])])


print("\n1. PŘEPOČET")
TH, TV = temp_h(H), temp_v(V); A = [tab(TH), tab(TV)]
hl = interval(A); pis("obě sady", hl)
pis("spotřebitelské", interval(A[:1], [1])); pis("výrobci", interval(A[1:], [1]))
B = [tab(temp_h(H, 2019)), tab(temp_v(V, 2019))]
pis("konec 2019", interval(B)); pis("  výrobci", interval(B[1:], [1]))
t3h = [tempo(H, [1996, 1997, 1998], [2002, 2003, 2004]), tempo(H, [2006, 2007, 2008], [2012, 2013, 2014]), tempo(H, [2016, 2017, 2018], [2023, 2024, 2025])]
t3v = [tempo(V, [2000, 2001, 2002], [2009, 2010, 2011]), tempo(V, [2013, 2014, 2015], [2023, 2024, 2025])]
pis("tříleté hranice", interval([tab(t3h), tab(t3v)]))
Z = tab(temp_h(bez(H, SLUZBY.__contains__)))
pis("jen zboží, obě sady", interval([Z, A[1]])); pis("  spotřebitelské", interval([Z], [1]))
pet = [list(t.v.nlargest(5).index) for t in A]
pis("bez pěti nejsilnějších", interval(A, ven=pet)); pis("  výrobci", interval(A[1:], [1], pet[1:]))
print("pět nejsilnějších:", pet, [round(t.v.nlargest(5).sum() / t.v.sum(), 3) for t in A])

print("\n2. PŮLKY")
for jm, u in (("zlevňovaly proti průměru", lambda x: x.clip(upper=0)), ("zdražovaly proti průměru", lambda x: x.clip(lower=0))):
    U = [tab(TH, u), tab(TV, u)]
    pis(jm + ", obě sady", interval(U)); pis("  spotřebitelské", interval(U[:1], [1])); pis("  výrobci", interval(U[1:], [1]))

print("\n3. PŘECHODY SPOTŘEBITELSKÝCH CEN")
for i, jm in enumerate(("1996–2005 → 2005–2015", "2005–2015 → 2015–2025")):
    pis(jm, interval([cv(TH[i], TH[i + 1])], [1]))

print("\n4. VÝROBCI A ROK 2019")
for k in range(2015, 2026):
    t = tab(temp_v(V, k)); pis(f"konec {k}", interval([t], [1])); pis("  bez pěti", interval([t], [1], pet[1:]))
P = TV[0]; pred, po = cv(P, tempo(V, [2012], [2019])), cv(P, tempo(V, [2019], [2025]))
roz = pred.assign(c=po.c - pred.c)
for jm, ven in (("všechny obory", ()), ("bez pěti", pet[1])):
    for n, t in (("2012–2019", pred), ("2019–2025", po), ("rozdíl", roz)): pis(f"{jm}: {n}", interval([t], [1], [ven]))
print("příspěvek pěti oborů k S:", {p: (round(pred.c[p] / pred.v.sum(), 3), round(po.c[p] / po.v.sum(), 3)) for p in pet[1]})

print("\n5. JINÉ VYSVĚTLENÍ")
def uvnitr(T): return [t - t.T.groupby(sk).transform("mean").T for t in T]
U = [tab(uvnitr(TH)), tab(uvnitr(TV))]
pis("(a) uvnitř skupin, obě sady", interval(U)); pis("  spotřebitelské", interval(U[:1], [1])); pis("  výrobci", interval(U[1:], [1]))
print("  podíl rozptylu, který zbude uvnitř skupin:", [round(u.v.sum() / a.v.sum(), 3) for u, a in zip(U, A)])
R = tab(temp_h(bez(H, lambda p: re.match(STAT, p))))
pis("(b) bez cen určených státem, obě sady", interval([R, A[1]])); pis("  spotřebitelské", interval([R], [1]))
