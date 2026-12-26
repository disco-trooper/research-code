"""Ostrý běh. Bez --schvaleno skončí dřív, než cokoli spočítá.

Ze složky zlevnovani:
nice -n 15 uv run --no-project --with numpy --with pandas python kod/ostry.py --schvaleno
Nanečisto na umělém světě se známým S (skutečné S se nedotkne):
... python kod/ostry.py --nanecisto 0.5 <složka>
"""
import hashlib, json, os, pathlib, sys, time
import numpy as np
import data as d, jadro as j

KOREN = pathlib.Path(__file__).resolve().parent.parent
VYS = KOREN / "vysledky"


def nacti(S=None):
    """krychle všech položek; S = číslo → skutečné hodnoty nahradí umělý svět"""
    H, V = d.eurostat("prc_hicp_aind")[0], d.eurostat("sts_inppd_a")[0]
    sady, zeme = [], []
    for jm, D in (("spotrebitel", d.spotrebitel(H, elektronika=True)), ("vyrobce", d.vyrobce(V))):
        L, z, p = d.kostka(D, d.ROKY[jm])
        sady.append(j.sada(L, d.ROKY[jm], p, j.HRANICE[jm])); zeme.append(z)
    jp, ca = np.log(d.japonsko()), np.log(d.kanada())
    if S is not None:
        import svety as sv
        rng = np.random.default_rng(99)
        sady = [sv.Vzor(s, rng).skutecne_tvary(S, rng) for s in sady]
        jp, ca = (x * 0 + rng.normal(size=x.shape).cumsum(0) / 50 for x in (jp, ca))
    return {"sady": sady, "zeme": zeme, "japonsko": jp, "kanada": ca}


def jen(s, polozky=None, zeme=None):
    L = s.L if zeme is None else s.L[:, zeme]
    m = np.ones(len(s.polozky), bool) if polozky is None else np.asarray(polozky)
    m = m & ((~np.isnan(L[0])).sum(0) >= 2)
    return s._replace(L=L[:, :, m], polozky=[p for p, x in zip(s.polozky, m) if x], skupiny=s.skupiny[m])


def hlavni_sady(D):
    s, v = D["sady"]
    return [jen(s, [not p.startswith(("CP08", "CP091")) for p in s.polozky]), v]


def nejsilnejsi(s, n=5):
    P = j.tempa(s.L, s.roky, j.obdobi(s.hranice))[:-1]
    v = j.slozky(P, P)[1]
    i = np.argsort(-v)[:n]
    return [s.polozky[x] for x in i], float(v[i].sum() / v.sum())


def desetina(s):
    """desetina nejrychleji zlevňujících věcí v jedné zemi: co dělaly v ostatních zemích tehdy a potom"""
    T, r = j.tempa(s.L, s.roky, j.obdobi(s.hranice)), []
    for t in range(len(T) - 1):
        for g in range(T.shape[1]):
            m = np.where(~np.isnan(T[t, g]))[0]
            v = m[np.argsort(T[t, g, m])[:max(1, round(len(m) / 10))]]
            jine = np.arange(T.shape[1]) != g
            r += [(np.nanmean(T[t, jine, i]), np.nanmean(T[t + 1, jine, i])) for i in v]
    a, b = np.mean(r, 0)
    return {"pripadu": len(r), "tehdy_%_rocne": float(a), "potom_%_rocne": float(b), "zustalo": float(b / a)}


def predpoved(s):
    """střední chyba předpovědi tempa (% ročně) v jedné zemi podle minulého tempa v ostatních"""
    T, e = j.tempa(s.L, s.roky, j.obdobi(s.hranice)), []
    for t in range(len(T) - 1):
        n = (~np.isnan(T[t])).sum(0)
        p = (np.nansum(T[t], 0) - np.nan_to_num(T[t])) / (n - 1)
        e.append(np.stack([T[t + 1] - x * p for x in (1, 0, .5)]).reshape(3, -1))
    return dict(zip(("naskok_trva", "zastavi_se", "trva_napul"), np.sqrt(np.nanmean(np.concatenate(e, 1) ** 2, 1)).tolist()))


def sklon(W):
    """obyčejný sklon příštího tempa na minulém, desetiletí 1985–2025, jedna země"""
    h, x, y, n = [1985, 1995, 2005, 2015, 2025], 0., 0., []
    for a, b, c in zip(h, h[1:], h[2:]):
        Q = W.loc[:, W.loc[a:c].notna().all()]
        p, f = ((Q.loc[v] - Q.loc[u]) / (v - u) * 100 for u, v in ((a, b), (b, c)))
        p, f = p - p.mean(), f - f.mean()
        x += float((p * f).sum()); y += float((p * p).sum()); n.append(Q.shape[1])
    return {"sklon": x / y, "polozek": n}


def drahe_zeme(s):
    """země, kde průměrná položka v některém období zdražovala o víc než 5 % ročně"""
    L = s.L[[s.roky.index(h) for h in s.hranice]]
    t = np.nanmean(np.diff(L, axis=0), axis=2) / np.diff(s.hranice)[:, None] * 100
    return t.max(0) > 5


def kroky(D, Z):
    hl, w = hlavni_sady(D), Z["vahy"]
    pet = [nejsilnejsi(s) for s in hl]
    drahe = [drahe_zeme(s) for s in hl]
    sl = [p not in d.SLUZBY for p in hl[0].polozky]
    return {
        "hlavni": lambda: j.odhad(hl, w),
        "tri_roky": lambda: j.odhad(hl, w, tri=True),
        "konec_2019": lambda: j.odhad(hl, w, konec=2019),
        "poradi": lambda: j.odhad(hl, w, rank=True),
        "bez_vysoke_inflace": lambda: j.odhad([jen(s, zeme=~m) for s, m in zip(hl, drahe)], w)
            | {"vynechane_zeme": [[z for z, x in zip(zz, m) if x] for zz, m in zip(D["zeme"], drahe)]},
        "bez_polska": lambda: j.odhad([jen(s, zeme=np.array([z != "PL" for z in zz])) for s, zz in zip(hl, D["zeme"])], w),
        "jen_zbozi": lambda: j.odhad([jen(hl[0], sl), hl[1]], w),
        "s_elektronikou": lambda: j.odhad(D["sady"], w),
        "bez_peti_nejsilnejsich": lambda: j.odhad(hl, w, vynech=[p for p, _ in pet])
            | {"nejsilnejsi": [p for p, _ in pet], "jejich_podil": [x for _, x in pet]},
        "desetina": lambda: {n: desetina(s) for n, s in zip(j.HRANICE, hl)},
        "predpoved": lambda: {n: predpoved(s) for n, s in zip(j.HRANICE, hl)},
        "japonsko": lambda: sklon(D["japonsko"]),
        "kanada": lambda: sklon(D["kanada"]),
    }


def souhrn(v, Z):
    k = Z["nasobek_chyby"]
    o = j.zaver(v["hlavni"], k, Z["Z"], v["tri_roky"], v["konec_2019"])
    z, h = v["jen_zbozi"]["S_sad"][0], v["hlavni"]["S_sad"][0]
    b = v["bez_peti_nejsilnejsich"]["S"]
    if abs(z - h) > .25: o["dovetky"].append(f"Výsledek silně závisí na službách: spotřebitelské S je {h:.2f}, jen ze zboží {z:.2f}.")
    if abs(b - o["S"]) > .25: o["dovetky"].append(f"Výsledek drží pár položek: bez pěti nejsilnějších v každé sadě je S {b:.2f}.")
    for n, p in v["predpoved"].items():
        trva = p["naskok_trva"] < p["zastavi_se"]
        if o["kod"] == ("většina zmizela" if trva else "většina vydržela"):
            kde = {"spotrebitel": "spotřebitelských cen", "vyrobce": "cen výrobců"}[n]
            o["dovetky"].append(f"O prodlužování to neplatí u {kde}: líp tam předpovídalo pravidlo „{'náskok trvá' if trva else 'náskok se zastaví'}“.")
    o["kazda_sada"] = {n: {"S": s, "interval": [s - k * e, s + k * e]} for n, s, e in
                       zip(j.HRANICE, v["hlavni"]["S_sad"], v["hlavni"]["chyba_sad"])}
    o["S_kontrol"] = {n: v[n]["S"] for n in v if "S" in v[n] and n != "hlavni"}
    return o


def uloz(cil, o):
    dil = cil.with_suffix(".dil")
    dil.write_text(json.dumps(o, ensure_ascii=False, indent=1)); os.replace(dil, cil)


def beh(D, Z, cil, razitko, pauza=0.):
    """každý krok hned uloží; hotové kroky po přerušení přeskočí"""
    cil.mkdir(parents=True, exist_ok=True)
    v = {}
    for jm, f in kroky(D, Z).items():
        s = cil / f"{jm}.json"
        if s.exists():
            o = json.loads(s.read_text())
            if o["razitko"] != razitko:
                sys.exit(f"STOP: {s} vznikl z jiných dat nebo jiného programu.")
        else:
            time.sleep(pauza)
            o = {"razitko": razitko, "vysledek": f()}
            uloz(s, o); o = json.loads(s.read_text())
        v[jm] = o["vysledek"]
    o = souhrn(v, Z)
    uloz(cil / "souhrn.json", {"razitko": razitko, "vysledek": o})
    return o


if __name__ == "__main__":
    Z = json.loads((VYS / "zamek.json").read_text())
    if d.otisky() != Z["otisky"]:
        sys.exit("STOP: data nesouhlasí s otisky ze zkoušky.")
    kod = [KOREN / "kod" / f"{n}.py" for n in ("data", "jadro", "ostry")] + [VYS / "zamek.json"]
    razitko = hashlib.sha256(b"".join(p.read_bytes() for p in kod)).hexdigest()[:16]
    a = sys.argv[1:]
    if a[:1] == ["--nanecisto"]:
        o = beh(nacti(float(a[1])), Z, pathlib.Path(a[2]), razitko + f"-nanecisto-{a[1]}", float(os.environ.get("PAUZA", 0)))
    elif a == ["--schvaleno"]:
        o = beh(nacti(), Z, VYS / "ostry", razitko)
    else:
        sys.exit("Ostrý běh musí schválit oponent (--schvaleno).")
    print(json.dumps(o, ensure_ascii=False, indent=1))
