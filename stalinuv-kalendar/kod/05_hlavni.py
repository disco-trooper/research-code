"""Hlavní výpočet podle PLAN.md verze 3.

  --test    umělá data (skutečné teploty se použijí jen na vzor chybějících dnů); ověří nález vložených 0,1 °C
  --zamek   uloží SHA-256 teplotních souborů a tohoto kódu
  --ostry   jediný skutečný běh; odmítne běžet podruhé nebo se změněnými soubory
"""
import csv, hashlib, json, sys
import numpy as np
from spolecne import *

R, SEED, OKNO = 5000, 19311202, 31
ZAMEK, VYSTUP = VYSL / "zamek_hlavni.json", VYSL / "hlavni.json"
KOD = [KOREN / "kod" / f for f in ("05_hlavni.py", "spolecne.py")]
SEZ = list(csv.DictReader(open(DATA / "seznam_stanic.csv", encoding="utf-8")))
SK = np.array([r["skupina"] for r in SEZ])
M, O, X = SK == "prumyslova", SK == "odlehla", SK == "mimo_SSSR"
TEZ = M & np.array([r["tezky_prumysl_A"] == "1" for r in SEZ])
VYN = vynechane()
BREZEN = {MES[i] - 1: i for i, d in enumerate(DNY) if d.month == 3 and d.day == 1}


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def odchylky(D):
    j, ok = np.ones(OKNO), np.isfinite(D)
    out = np.full(D.shape, np.nan)
    for s in range(D.shape[1]):
        n = np.convolve(ok[:, s], j, "same")
        v = ok[:, s] & (n >= 15)
        out[v, s] = D[v, s] - (np.convolve(np.where(ok[:, s], D[:, s], 0), j, "same")[v] / n[v])
    out[VYN] = np.nan
    return out


def kalendar(k):
    """k: posun v každém měsíci -> 0/1 dny volna; při k=0 v únoru je volno i 1. března"""
    K = ((DEN + k[MES]) % 6 == 0) & (DEN + k[MES] <= 30)
    for unor, i in BREZEN.items():
        if k[unor] == 0: K[i] = True
    return K


def kalendare(rng):
    pos = rng.integers(0, 6, size=(R, MES.max() + 1))
    return np.vstack([kalendar(np.zeros(MES.max() + 1, int))] + [kalendar(k) for k in pos]).astype(float)


def kontrast(A, K, proti=None):
    """průměr dnů volna minus průměr ostatních (jen dny v masce `proti`), kalendáře x stanice"""
    if proti is not None:
        A = np.where(proti[:, None], A, np.nan)
    ok = np.isfinite(A); Y = np.where(ok, A, 0)
    s1, n1 = K @ Y, K @ ok.astype(float)
    return s1 / n1 - (Y.sum(0) - s1) / (ok.sum(0) - n1)


def soud(g):
    """řádek 0 = skutečný kalendář, ostatní náhodné"""
    h, nah = g[0], np.abs(g[1:])
    q = np.sort(nah)[int(np.ceil(.95 * (len(nah) + 1))) - 1]
    return {"rozdil": round(float(h), 4), "p": round((1 + int((nah >= abs(h)).sum())) / (len(nah) + 1), 4),
            "interval95": [round(float(h - q), 4), round(float(h + q), 4)]}


def zaver(h, m):
    if h["p"] <= .05: return "městský rozdíl; před zveřejněním nutný nezávislý přepočet"
    if m["p"] <= .05: return "neurčeno: rozdíl ve městech nelze odlišit od odlehlých stanic, za nález se nevydává"
    return "nenašli jsme nic"


def nacti_vse():
    T = np.array([nacti(r["id"])[:2] for r in SEZ])  # stanice x (TMAX, TMIN) x dny
    T[~np.isfinite(T).all(1).repeat(2).reshape(len(SEZ), N, 2).transpose(0, 2, 1)] = np.nan
    return T[:, 0].T, T[:, 1].T


def tydny(rng):
    """sedmidenní rytmus: neděle proti ostatním; náhoda = jiný den v týdnu v každém 28denním bloku"""
    dow, blok = np.array([d.weekday() for d in DNY]), np.arange(N) // 28
    w = np.vstack([np.full((1, blok.max() + 1), 6), rng.integers(0, 7, size=(R, blok.max() + 1))])
    return (dow[None] == w[:, blok]).astype(float)


def test():
    tx, tn = nacti_vse(); ok = np.isfinite(tx - tn); del tx, tn
    rng = np.random.default_rng(1); K = kalendare(np.random.default_rng(SEED)); skut = K[0].astype(bool)
    assert skut.sum() == sum(d.day in (6, 12, 18, 24, 30) for d in DNY) + sum(d.month == 3 and d.day == 1 for d in DNY)
    h0, h1, p0, p1 = [], [], [], []
    for _ in range(200):
        e = rng.normal(size=(N, 1)) * .8 + rng.normal(size=(N, len(SEZ))) * 2.5
        for i in range(1, N): e[i] += .27 * e[i - 1]
        for vloz, hh, pp in ((0, h0, p0), (.1, h1, p1)):
            D = np.where(ok, e + vloz * skut[:, None] * M, np.nan)
            C = kontrast(odchylky(D)[:, M | O], K[:1001]); m = M[M | O]
            v = soud(C[:, m].mean(1) - C[:, ~m].mean(1)); hh.append(v["rozdil"]); pp.append(v["p"])
    r = {"prirustek_pri_vlozenych_0.1": round(float(np.mean(np.subtract(h1, h0))), 4), "falesne_nalezy": float(np.mean(np.array(p0) <= .05)),
         "nalezeno_0.1": float(np.mean(np.array(p1) <= .05)), "opakovani": 200}
    r["prosel"] = .08 <= r["prirustek_pri_vlozenych_0.1"] <= .12 and r["falesne_nalezy"] <= .10
    print(r); (VYSL / "test_hlavni.json").write_text(json.dumps(r, indent=1))


def otisky():
    return {str(p.relative_to(KOREN)): sha(p) for p in KOD + [DATA / "seznam_stanic.csv"] + [DATA / "dly" / f"{r['id']}.dly" for r in SEZ]}


def ostry():
    assert not VYSTUP.exists(), "hlavní výpočet už proběhl"
    assert json.loads(ZAMEK.read_text()) == otisky(), "soubory se od zamčení změnily"
    tx, tn = nacti_vse(); A = odchylky(tx - tn); K = kalendare(np.random.default_rng(SEED)); volno = K[0].astype(bool)
    C = kontrast(A, K); sud = kontrast(A, K, DEN % 2 == 0)
    g = lambda c, m: c[:, m].mean(1)
    mesta, H = soud(g(C, M)), soud(g(C, M) - g(C, O))
    r36 = np.array([d.year < 1936 for d in DNY])
    v = {"H_mesta_minus_odlehle": H, "ZAVER": zaver(H, mesta), "mesta": mesta, "odlehle": soud(g(C, O)), "mimo_SSSR": soud(g(C, X)),
         "tezky_prumysl": soud(g(C, TEZ)), "H_proti_sudym_dnum": soud(g(sud, M) - g(sud, O))}
    for jm, m in (("H_pred_1936", r36), ("H_od_1936", ~r36)):
        c = kontrast(A, K, m); v[jm] = soud(g(c, M) - g(c, O))
    for jm, T in (("TMAX", tx), ("TMIN", tn)):
        c = kontrast(odchylky(T), K); v[f"{jm}_mesta"], v[f"{jm}_odlehle"] = soud(g(c, M)), soud(g(c, O))
    c = kontrast(A, tydny(np.random.default_rng(SEED + 1))); v["nedele_mesta"], v["nedele_mesta_minus_odlehle"] = soud(g(c, M)), soud(g(c, M) - g(c, O))
    den = ~VYN
    for jm, m in (("mesta", M), ("odlehle", O)):
        for kdy, w in (("volno", den & volno), ("ostatni", den & ~volno)):
            a = np.concatenate([tx[w][:, m].ravel(), tn[w][:, m].ravel()]); f = np.isfinite(a)
            v[f"zapis_{jm}_{kdy}"] = {"chybi": round(float(1 - f.mean()), 4), "konci_0_nebo_5": round(float((np.rint(a[f] * 10) % 5 == 0).mean()), 4)}
    VYSTUP.write_text(json.dumps(v, ensure_ascii=False, indent=1)); print(json.dumps(v, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    {"--test": test, "--zamek": lambda: ZAMEK.write_text(json.dumps(otisky(), indent=1)), "--ostry": ostry}[sys.argv[1]]()
