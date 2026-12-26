"""Pět testů oponenta, viz TESTY.md. Nečte ani neimportuje program autora, jen jeho data a losy.
Ze složky stesti-losu: nice -n 15 uv run python oponentura-vysledku/testy.py <složka data>"""
import json
import sys
from pathlib import Path

import numpy as np
import polars as pl

D = Path(sys.argv[1]).expanduser()
KRAJ = [0, 365, 730, 1095, 1461, 1826, 2191, 2556, 2922]
den = lambda s: int(np.datetime64(s, "D").astype(int))

v = pl.read_parquet(D / "pole.parquet").filter("v")
s = np.load(D / "losy/skutecne.npz")
L, stred = s["celek"], s["stred"]
W = np.load(D / "losy/nove_celek.npy", mmap_mode="r")
W1 = np.load(D / "losy/nove_prvni.npy", mmap_mode="r")
pid, day = v["pid"].to_numpy(), v["day"].to_numpy()
assert len(v) == len(L) == W.shape[1]
u = pl.read_parquet(D / "ucasti.parquet")


def pocet(p, d, od, do):
    """Počet událostí hráče v oknech (od, do] dní po začátku turnaje."""
    k = np.sort(np.asarray(p, np.int64) * 10**6 + np.asarray(d, np.int64))
    z = pid.astype(np.int64) * 10**6 + day
    return np.searchsorted(k, z + do, "right") - np.searchsorted(k, z + od, "right")


HL = [pocet(u["pid"], u["day"], KRAJ[a], KRAJ[a + 1]) for a in range(8)]
rok = np.column_stack([h > 0 for h in HL]).astype(float)


def udaje(m):
    x = v.filter(pl.Series(m))
    n = lambda c: x[c].to_numpy().astype(float)
    vek, por, e = n("age"), n("rank"), n("elo") / 400 - 4
    r = (x["day"].to_numpy().astype("datetime64[D]").astype("datetime64[Y]")).astype(int)
    vek0 = np.where(np.isnan(vek), 0, vek / 10 - 2)
    c = [np.ones(len(x)), e, e**2, np.log1p(n("n")), vek0, np.where(np.isnan(vek), 0, vek0**2), np.isnan(vek), np.isnan(por),
         np.log(np.where(np.isnan(por), 1, por)), x["sex"].to_numpy() == "W", n("k"), stred[m]]
    X = np.column_stack(c + [r == q for q in np.unique(r)[1:]]).astype(float)
    return X[:, X.std(0) + (np.arange(X.shape[1]) == 0) > 0]


def spocti(Y, m=None, vaha=None, luck=L, nove=W):
    """Číslo a 2 000 čísel z nových losů pro každý sloupec Y."""
    m = np.ones(len(v), bool) if m is None else m
    Y = np.asarray(Y, float).reshape(len(v), -1)[m]
    w = np.ones(m.sum()) if vaha is None else vaha[m]
    X, q = udaje(m), np.sqrt(w)[:, None]
    R = Y - X @ np.linalg.lstsq(X * q, Y * q, rcond=None)[0]
    b = (luck[m] * w) @ R / ((luck[m] ** 2) @ w)
    n = []
    for a in range(0, len(nove), 100):
        z = np.asarray(nove[a:a + 100][:, m], float)
        n.append((z * w) @ R / ((z * z) @ w)[:, None])
    return b, np.concatenate(n)


def iv(b, n, hl=0.95):
    a = (1 - hl) / 2
    lo, hi = np.quantile(n, [a, 1 - a])
    return dict(bodu=round(100 * b, 3), od=round(100 * (b - hi), 3), do=round(100 * (b - lo), 3), chyba=round(100 * n.std(), 3), z=round(b / n.std(), 2))


V = {}
# 1
b5, n5 = spocti(rok[:, :5])
poc = pl.Series(pid).value_counts()
kolik = pl.DataFrame({"pid": pid}).join(poc.rename({poc.columns[0]: "pid", "count": "c"}), on="pid", how="left", maintain_order="left")["c"].to_numpy()
prvni = pl.DataFrame({"pid": pid, "i": np.arange(len(v)), "d": day, "k": v["k"]}).sort("d", "k").unique("pid", keep="first")["i"].to_numpy()
h = iv(b5[4], n5[:, 4])
okno = lambda od, do: (day + KRAJ[5] >= den(od)) & (day + KRAJ[4] + 1 <= den(do))
r_ = day.astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970
V["1 hlavní"] = h | {"závěr": "pomáhá" if h["od"] > 0 else "škodí" if h["do"] < 0 else "velký vylučujeme" if h["od"] > -2.5 and h["do"] < 2.5 else "nevíme"}
V["1 text"] = {
    "startů, hráčů, losů": [len(v), len(np.unique(pid)), v.select("sex", "tourney_id").n_unique()],
    "hraje v 5. roce: startů": rok[:, 4].mean(), "hraje v 5. roce: hráčů, od prvního startu ve výběru": rok[prvni, 4].mean(),
    "hraje v 5. roce: hráčů, průměr jejich startů": float((rok[:, 4] / kolik).sum() / (1 / kolik).sum()),
    "štěstí: průměr |x|, sm. odchylka, nejvyšší, nejnižší": [np.abs(L).mean(), L.std(), L.max(), L.min()],
    "podíl hráčů s 1–2 starty, s 5+": [float((1 / kolik)[kolik <= 2].sum() / len(prvni)), float((1 / kolik)[kolik >= 5].sum() / len(prvni))],
    "váha (štěstí²) hráčů s 1–2 starty, s 5+": [float((L**2)[kolik <= 2].sum() / (L @ L)), float((L**2)[kolik >= 5].sum() / (L @ L))],
    "starty 2015–16, 2017–19": [int(np.isin(r_, [2015, 2016]).sum()), int(np.isin(r_, [2017, 2018, 2019]).sum())],
    "průměrné |štěstí| součtu na hráče": float(np.abs(pl.DataFrame({"p": pid, "l": L}).group_by("p").agg(pl.col("l").sum())["l"].to_numpy()).mean()),
}
V["2 roky 1–5"] = [iv(b5[a], n5[:, a]) for a in range(5)]


# 2
def primka(b, n):
    t = np.arange(b.shape[-1]) - (b.shape[-1] - 1) / 2
    return iv(b @ t / (t @ t), n @ t / (t @ t))


V["2 přímka 1–5, bodů za rok"], V["2 přímka 2–5, bodů za rok"] = primka(b5, n5), primka(b5[1:], n5[:, 1:])
zlom = np.array([np.r_[np.full(c, 1 / c), np.full(5 - c, -1 / (5 - c))] for c in range(1, 5)])
sb, sn = zlom @ b5 / (n5 @ zlom.T).std(0), (n5 @ zlom.T) / (n5 @ zlom.T).std(0)
V["2 zlomy po roce 1..4"] = {"bodů": (100 * zlom @ b5).round(2).tolist(), "z": sb.round(2).tolist(), "p největšího": float((np.abs(sn).max(1) >= np.abs(sb).max()).mean())}
V["2 rozdíl 3. a 5. roku"] = iv(b5[2] - b5[4], n5[:, 2] - n5[:, 4])
m8 = day <= den("2018-05-31")
b8, n8 = spocti(rok, m8)
V["2 roky 1–8, starty do 5/2018"] = {"startů": int(m8.sum()), "základ %": (100 * rok[m8].mean(0)).round(1).tolist(), "roky": [iv(b8[a], n8[:, a]) for a in range(8)]}
V["2 průměr 6–8"], V["2 průměr 4–8"] = iv(b8[5:].mean(), n8[:, 5:].mean(1)), iv(b8[3:].mean(), n8[:, 3:].mean(1))

# 3
S = D / "surova"
kv, zeb = [], []
for f in sorted(S.glob("*_matches*.csv")):
    x = pl.read_csv(f, columns=["tourney_date", "winner_id", "loser_id"], infer_schema=False)
    for c in ("winner_id", "loser_id"):
        kv.append(x.select(p=pl.col(c).cast(pl.Float64, strict=False).cast(pl.Int64, strict=False) + (0 if f.name.startswith("atp") else 10**8),
                           d=pl.col("tourney_date").cast(pl.Float64, strict=False).cast(pl.Int64, strict=False).cast(pl.Utf8).str.to_date("%Y%m%d", strict=False).cast(pl.Int32)))
for f in sorted(S.glob("*_rankings_*.csv")):
    zeb.append(pl.read_csv(f, columns=["ranking_date", "rank", "player"], infer_schema=False).select(
        p=pl.col("player").cast(pl.Int64, strict=False) + (0 if f.name.startswith("atp") else 10**8), d=pl.col("ranking_date").str.to_date("%Y%m%d", strict=False).cast(pl.Int32),
        r=pl.col("rank").cast(pl.Float64, strict=False)))
kv, zeb = pl.concat(kv).drop_nulls(), pl.concat(zeb).drop_nulls()
O5 = (KRAJ[4], KRAJ[5])
cokoli = (pocet(kv["p"], kv["d"], *O5) > 0) | (pocet(zeb["p"], zeb["d"], *O5) > 0)
b3, n3 = spocti(np.column_stack([cokoli, HL[4]]))
V["3a hraje cokoli nebo je v žebříčku, 97,5%"] = iv(b3[0], n3[:, 0], 0.975) | {"základ %": 100 * cokoli.mean()}
V["3b počet hlavních soutěží ×100, 97,5%"] = iv(b3[1], n3[:, 1], 0.975) | {"průměr ×100": 100 * HL[4].mean()}

# 4
b4, n4 = spocti(rok[:, 4], vaha=1 / kolik)
V["4a každý hráč stejně"] = iv(b4[0], n4[:, 0])
bez = ~okno("2020-03-01", "2021-12-31")
b4, n4 = spocti(rok[:, 4], bez)
V["4b bez pandemie"] = iv(b4[0], n4[:, 0]) | {"startů": int(bez.sum())}

# 5
top = lambda q: (lambda z: pocet(z["p"], z["d"], *O5) > 0)(zeb.filter(pl.col("r") <= q))
uu = u.sort("pid", "day", "tourney_id").with_columns(y=pl.Series(u.sort("pid", "day", "tourney_id")["day"].to_numpy().astype("datetime64[D]").astype("datetime64[Y]").astype(int)))
med = uu.group_by("sex", "y", "pid", maintain_order=True).agg(pl.col("elo_po").last()).group_by("sex", "y").agg(med=pl.col("elo_po").median())
uu = uu.join(med, on=["sex", "y"], how="left", maintain_order="left")
posl = np.searchsorted(uu["pid"].to_numpy().astype(np.int64) * 10**6 + uu["day"].to_numpy(), pid.astype(np.int64) * 10**6 + day + KRAJ[5], "right") - 1
dobre = (rok[:, 4] > 0) & (uu["elo_po"] > uu["med"]).to_numpy()[posl]
M, zadny = (v["sex"] == "M").to_numpy(), v["rank"].is_null().to_numpy()
f = {f"rok {a + 1}": (b5[a], n5[:, a]) for a in range(4)}
bb, nn = spocti(np.column_stack([top(500), top(250), dobre]))
f |= {jm: (bb[i], nn[:, i]) for i, jm in enumerate(["500", "250", "hraje dobře"])}
for jm, m in {"bez žebříčku": zadny, "muži": M, "ženy": ~M, "bez náhradníků": ~v["s_nahradnikem"].to_numpy()}.items():
    bb, nn = spocti(rok[:, 4], m)
    f[jm] = (bb[0], nn[:, 0])
bb, nn = spocti(rok[:, 4], luck=s["prvni"], nove=W1)
f["první kolo"] = (bb[0], nn[:, 0])
mx = np.abs(np.column_stack([n / n.std() for _, n in f.values()])).max(1)
V["5 dvanáct doplnění"] = {jm: iv(b, n) | {"p opravené": float((mx >= abs(b / n.std())).mean())} for jm, (b, n) in f.items()}

t = json.dumps(V, ensure_ascii=False, indent=1, default=float)
(Path(__file__).parent / "vystup.json").write_text(t)
print(t)
