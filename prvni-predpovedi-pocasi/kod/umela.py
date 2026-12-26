"""P8–P10 na umělých datech se skutečným kalendářem, 300 dvojicemi dnů a střídáním krajů i stanic. Hotové pokusy se přeskočí: data/umela-3c.jsonl."""
import datetime as dt, json, sys, zlib
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from jadro import *
from jadro import souhrn_prumer
from vitr import ZAKLAD
K = Path(__file__).resolve().parent.parent; Z2 = json.loads((K / "vysledky" / "zkouska2.json").read_text())["vstup_umela"]
SIRKY = np.array(Z2["sirky"]); POUZ = .74; CHYBI = Z2["chybi"]
POCASI = {"zaklad": (.45, 1.15, .75, .55), "kraje_shodne": (.45, 1.37, .1, .55), "kratka_pamet": (.1, 1.15, .75, .55)}   # paměť, společná, krajová složka, šum stanice
den = lambda *a: dt.date(*a).toordinal() - D0
DOBY = [(den(1862, 6, 16), ["sever", "irsko", "stred", "vychod", "jih"]), (den(1863, 9, 1), list(ZAKLAD)),
        (den(1864, 1, 1), ["severovychod63", "zapad63", "jih63", "jihovychod63"]), (DNI, ["sever", "zapad", "jih", "vychod"])]   # odhad ze 40 listů
ZK = np.array([next(i for i, k in enumerate(ZAKLAD) if s in KRAJE[k]) for s in STANICE])
NIKDY = ["thurso", "wick", "greenock", "bristol", "hull", "kew", "milford", "rochespoint"]; DO63 = ["portrush", "berwick", "portland"]; OD64 = ["greencastle", "capeclear"]
SI = lambda v: [STANICE.index(s) for s in v]
MESICE = [(y, m) for y in range(1862, 1866) for m in range(1, 13) if (y, m) <= (1865, 4)]
VSEDNI = {q: [i for i in range(DNI - 3) if (ROK[i], MES[i]) == q and DATA[i].weekday() < 5 and (ROK[i + 1], MES[i + 1]) <= (1865, 4)] for q in MESICE}


def pocasi(r, par):
    ro, spol, kra, st = par; n = DNI
    e = r.normal(size=(n, 7, 2)); x = np.empty_like(e); x[0] = e[0]
    for i in range(1, n): x[i] = ro * x[i - 1] + np.sqrt(1 - ro * ro) * e[i]
    f = MES * np.pi / 6; v = np.stack([-.25 + .15 * np.cos(f), -.65 + .3 * np.sin(f)], -1)[:, None] + spol * x[:, :1] + kra * x[:, 1:]
    s = v[:, ZK] + st * r.normal(size=(n, len(STANICE), 2)); O = np.round(np.arctan2(s[..., 1], s[..., 0]) / R / 22.5) * 22.5 % 360
    O[r.random(O.shape) < CHYBI] = np.nan; O[:, SI(NIKDY)] = np.nan; O[den(1864, 1, 1):, SI(DO63)] = np.nan; O[:den(1864, 1, 1), SI(OD64)] = np.nan
    O[[i for i in range(n) if DATA[i].weekday() == 6 and i < den(1864, 10, 2)]] = np.nan
    return v, O


def smer_kraje(v, d, k): return v[d][ZK[IX[k]]].mean(0)


def pokus(r, par, um, tabulka=None):
    """Řádky jednoho pokusu; um = podíl znalosti zítřka. S tabulkou píše předpovídač přesně obvyklý vítr."""
    v, O = pocasi(r, par); osm = set(r.permutation(len(MESICE))[:300 - 7 * len(MESICE)]); X = []
    for j, q in enumerate(MESICE):
        for d in r.choice(VSEDNI[q], 7 + (j in osm), replace=False):
            for k in next(s for a, s in DOBY if d < a):
                if r.random() > POUZ: continue
                w = r.choice(SIRKY); g = 0 if w / 22.5 % 2 == 0 else 11.25; f = um * smer_kraje(v, d + 1, k) + (1 - um) * smer_kraje(v, d, k) + .9 * r.normal(size=2)
                u = np.arctan2(f[1], f[0]) / R if tabulka is None else tabulka[k, MES[d + 1], w]
                X.append((d, k, (np.round((u - g) / 22.5) * 22.5 + g) % 360, w))
    de, k, c, w = map(np.array, zip(*X)); m = pouzitelne(de, k, O, O, 1); return de[m], k[m], c[m], w[m], O


def hruba_sila(de, k, w, O):
    """Tentýž obvyklý vítr počítaný jinak: bez tabulek, den po dni a stanici po stanici."""
    out = []; pam = {}
    for d, kk, ww in zip(de, k, w):
        cil = DATA[d + 1]; q = (kk, cil.month, cil.year, ww)
        if q not in pam:
            M = [O[i, STANICE.index(s)] for i, x in enumerate(DATA) if min((x.month - cil.month) % 12, (cil.month - x.month) % 12) <= 1
                 and x.year + (1 if x.month - cil.month > 6 else -1 if cil.month - x.month > 6 else 0) != cil.year for s in KRAJE[kk]]; M = [x for x in M if x == x]
            sx, sy = sum(np.cos(x * R) for x in M), sum(np.sin(x * R) for x in M)
            pam[q] = max((sum(min((x - s) % 360, (s - x) % 360) <= ww / 2 + 1e-6 for x in M), round(np.cos(s * R) * sx + np.sin(s * R) * sy, 6), -s) for s in np.arange(32) * 11.25)
        out.append(-pam[q][2])
    return np.array(out)


class Rozbity(Obvykly):
    """Stará chyba: u 28 % dvojic kraj a měsíc se tiše použije sever."""
    def __call__(self, k, mes, bez, w): return super().__call__("sever" if zlib.crc32(f"{k}{mes}".encode()) % 100 < 28 else k, mes, bez, w)


def delta(x):
    s, _ = souperi(*x, x[4]); return s["fitzroy"] - s["kombinace"]


if __name__ == "__main__":
    out = K / "data" / "umela-3c.jsonl"; H = {}
    for l in out.open() if out.exists() else []:
        try: h = json.loads(l); H[h["id"]] = h
        except json.JSONDecodeError: print("useknutý řádek přeskočen")      # vypnutí počítače uprostřed zápisu
    fo = out.open("a"); fo.write("\n" if out.stat().st_size else "")
    H.pop(None, None)
    def krok(i, fce):
        if i not in H: H[i] = dict(id=i, **fce()); fo.write(json.dumps(H[i], default=float) + "\n"); fo.flush()
        return H[i]
    gen = lambda *a: np.random.default_rng([zlib.crc32(str(x).encode()) for x in a])
    V = {}
    for jm, par in POCASI.items():
        def kal():
            t = [(um, np.mean([100 * souhrn_prumer(delta(x), x[0]) for x in (pokus(gen(jm, "kal", i), par, um) for i in range(80))])) for um in np.linspace(0, 1, 9)]
            return dict(tab=t, um=[float(np.interp(z, [a[1] for a in t], [a[0] for a in t])) for z in (0, 8)])
        um = krok(f"{jm}|kal", kal)["um"]; print(jm, um, flush=True)
        for z, u in zip((0, 8), um):
            pr = krok(f"{jm}|{z}|pravda", lambda: dict(d=np.mean([100 * souhrn_prumer(delta(x), x[0]) for x in (pokus(gen(jm, z, "pravda", i), par, u) for i in range(600))])))["d"]
            def jeden(i):
                r = gen(jm, z, "pokus", i); x = pokus(r, par, u); s = souhrn(delta(x), x[0]); s["zaver"] = zaver(s)
                if i < 40: s["f1"] = F1(*x[:4], x[4], x[4], r, 10)
                if i < 5: s["hruba"] = float(np.abs(souperi(*x, x[4])[1]["obvykly"] - hruba_sila(x[0], x[1], x[3], x[4])).max())
                return s
            P = [krok(f"{jm}|{z}|{i}", lambda: jeden(i)) for i in range(500)]; d = np.array([p["d"] for p in P])
            V[f"{jm}, vloženo {z}"] = dict(pravda=pr, zkresleni=d.mean() - pr, kryti=np.mean([p["ci95"][0] <= pr <= p["ci95"][1] for p in P]), chyba=d.std(), chyba_hlasena=np.mean([p["se"] for p in P]), mdd=2.8 * max(d.std(), np.mean([p["se"] for p in P])),
                se_nad_17=np.mean([p["se"] > 1.7 for p in P]), f1=np.mean([p["f1"] for p in P if "f1" in p]), hruba_sila_rozdil=max(p["hruba"] for p in P if "hruba" in p), zavery={q: sum(p["zaver"] == q for p in P) for q in sorted({p["zaver"] for p in P})})
        # F2 u předpovídače, který píše přesně dlouhodobý obvyklý vítr
        def tabulka():
            C = {}
            for i in range(40):
                o = Obvykly(pocasi(gen(jm, "tab", i), par)[1]).C.sum(0)
                for m in range(1, 13):
                    for k in KRAJE: C[k, m] = C.get((k, m), 0) + o[m][IX[k]].sum(0)
            return {"t": [[k, m, float(w), float(RUZICE[np.argmax([(h * (np.abs((RUZICE - s + 180) % 360 - 180) <= w / 2 + 1e-6)).sum() for s in RUZICE])])] for (k, m), h in C.items() for w in np.unique(SIRKY)]}
        T = {(k, m, w): s for k, m, w, s in krok(f"{jm}|tab", tabulka)["t"]}
        def f2(i, kdo):
            r = gen(jm, "f2", kdo, i); x = pokus(r, par, um[1], T if kdo == "obvykly" else None); return dict(d=F2(*x[:4], x[4], r, 10, Rozbity if kdo == "stara_chyba" else Obvykly))
        for kdo in ("obvykly", "umi8", "stara_chyba"):
            d = np.array([krok(f"{jm}|f2|{kdo}|{i}", lambda: f2(i, kdo))["d"] for i in range(200)]); V[f"{jm}, F2 {kdo}"] = dict(prumer=d.mean(), rozptyl=d.std(), nad_2_body=(d > 2).mean())
    (K / "vysledky" / "umela-3-po-verdiktu.json").write_text(json.dumps(V, ensure_ascii=False, indent=1, default=float)); print(json.dumps(V, ensure_ascii=False, indent=1, default=float))
