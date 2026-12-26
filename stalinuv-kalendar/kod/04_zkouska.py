"""Kroky 3 a 4: chyba skupin na náhodných kalendářích a nález vloženého rozdílu 0,1 °C.

Zakrytí: skutečné dny volna (6, 12, 18, 24, 30 a 1. 3.) se mažou hned po načtení, před klouzavým průměrem.
Náhodný kalendář: v každém měsíci posun 1..5 dnů zpět (6-k, 12-k, ... 30-k), stejný pro všechny stanice; posun 0 se nelosuje.
Vypisuje se jen směrodatná odchylka kontrastu, nikdy jeho průměr ani hodnota podle posunu.
Tento soubor neumí hlavní výpočet: skutečné dny v datech už nejsou.
"""
import csv, hashlib, json
import numpy as np
from spolecne import *

R, R_VLOZ, VLOZ, SEED = 5000, 500, 0.1, 19311201
OKNO = 31


def odchylky(D):
    """odečte 31denní klouzavý průměr stanice (sloupce = stanice)"""
    j = np.ones(OKNO)
    ok = np.isfinite(D)
    out = np.full(D.shape, np.nan)
    for s in range(D.shape[1]):
        n = np.convolve(ok[:, s], j, "same")
        out[:, s] = np.where(n >= 15, D[:, s] - np.convolve(np.where(ok[:, s], D[:, s], 0), j, "same") / np.maximum(n, 1), np.nan)
    return out


def kontrast(A, K):
    """A: dny x stanice, K: kalendáře x dny (0/1) -> kalendáře x stanice: průměr dnů volna minus průměr ostatních"""
    ok = np.isfinite(A)
    X = np.where(ok, A, 0)
    s1, n1 = K @ X, K @ ok.astype(float)
    return s1 / n1 - (X.sum(0) - s1) / (ok.sum(0) - n1)


if __name__ == "__main__":
    b = (DATA / "seznam_stanic.csv").read_bytes()
    assert hashlib.sha256(b).hexdigest() == json.loads((DATA / "seznam_stanic.zamek.json").read_text())["sha256"]
    sez = list(csv.DictReader(b.decode().splitlines()))
    ZAK, VYN = zakryte(), vynechane()
    D = np.empty((N, len(sez)))
    for s, r in enumerate(sez):
        x, n, _ = nacti(r["id"])
        D[:, s] = x - n
    D[ZAK] = np.nan
    A = odchylky(D)
    A[VYN] = np.nan

    rng = np.random.default_rng(SEED)
    k = rng.integers(1, 6, size=(R, MES.max() + 1))
    K = (((DEN[None, :] + k[:, MES]) % 6 == 0) & (DEN + k[:, MES] <= 30)).astype(float)
    assert not K[:, ZAK & (DEN != 1)].any()  # posunutý kalendář se smí potkat jen s 1. březnem (posun 5)
    K[:, ZAK] = 0
    assert (k > 0).all()

    sk = np.array([r["skupina"] for r in sez]); tez = np.array([r["tezky_prumysl_A"] == "1" for r in sez])
    P = sk == "prumyslova"
    skup = {"prumyslova": P, "z toho tezky prumysl (A)": P & tez, "odlehla": sk == "odlehla", "mimo_SSSR": sk == "mimo_SSSR"}
    C = kontrast(A, K)
    vysl = {"kalendaru": R, "seed": SEED, "chyba_C": {}, "stanic": {}}
    print("smerodatna odchylka kontrastu na nahodnych kalendarich (°C):")
    for jm, m in skup.items():
        g = C[:, m].mean(1)
        vysl["chyba_C"][jm], vysl["stanic"][jm] = round(float(g.std()), 4), int(m.sum())
        print(f"  {jm}: {m.sum()} stanic, {g.std():.4f}; jedna stanice typicky {np.median(C[:, m].std(0)):.3f}")
    g = C[:, P].mean(1) - C[:, sk == "odlehla"].mean(1)
    vysl["chyba_C"]["prumyslova minus odlehla"] = round(float(g.std()), 4)
    print(f"  prumyslova minus odlehla: {g.std():.4f}")
    r36 = np.array([d.year < 1936 for d in DNY])
    for jm, m in (("prumyslova pred 1936", r36), ("prumyslova od 1936", ~r36)):
        B = A.copy(); B[~m] = np.nan
        g = kontrast(B[:, P], K).mean(1)
        vysl["chyba_C"][jm] = round(float(g.std()), 4)
        print(f"  {jm}: {g.std():.4f}")

    # krok 4: rozdíl vložený do surových dat, celý výpočet znovu, párově proti témuž kalendáři bez vložení
    sd = C[:, P].mean(1).std()
    roz, nal = [], []
    for i in range(R_VLOZ):
        B = odchylky(D[:, P] + VLOZ * K[i][:, None])
        B[VYN] = np.nan
        c = kontrast(B, K[i:i + 1])[0].mean()
        roz.append(c - C[i, P].mean()); nal.append(abs(c) > 1.96 * sd)
    v = {"prumer": round(float(np.mean(roz)), 4), "min": round(float(np.min(roz)), 4), "max": round(float(np.max(roz)), 4),
         "podil_nalezenych_5pct": round(float(np.mean(nal)), 3), "kalendaru": R_VLOZ}
    vysl["vlozeno_0.1"] = v
    vysl["nejmensi_rozdil_80pct_sila"] = round(float(2.8 * sd), 3)
    print("vlozeno 0,1 °C ->", v, "| s 80% silou lze najit", vysl["nejmensi_rozdil_80pct_sila"])
    pr, od = vysl["stanic"]["prumyslova"], vysl["stanic"]["odlehla"]
    vysl["podminky"] = {"stanice": pr >= 20 and od >= 10, "chyba<=0.05": bool(sd <= .05), "vlozeno 0.08-0.12": .08 <= v["prumer"] <= .12}
    print(vysl["podminky"])
    (VYSL / "zkouska.json").write_text(json.dumps(vysl, ensure_ascii=False, indent=1))
