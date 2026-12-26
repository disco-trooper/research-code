"""Hlavní výpočet podle PLAN.md. Bez souboru skladky/SCHVALENO se na skutečných datech nespustí.
  hlavni.py          ostrý běh
  hlavni.py --test   jen umělá data (P8)"""
import collections, json, math, pathlib, random, statistics, sys
from spolecne import D, cislo, info, nacti, tuny, vlastnik, vyber
KOREN = pathlib.Path(__file__).parent.parent
KONEC, PRAH = 2023, 0.01

def stav(f, t, I, T):
    """True = přestala přijímat, False = jela dál, None = nelze určit."""
    c, mez = t + 2, PRAH * T[2011][f]
    if T[c].get(f) is not None: return T[c][f] <= mez
    if any(T[y].get(f, 0) > mez for y in range(c + 1, KONEC + 1)): return False
    if any(I[y].get(f, {}).get("is_landfill_open") == "N" for y in range(2012, c + 1)): return True
    return None

def kvantil_t(st):
    """97,5% kvantil Studentova t, Cornishova-Fisherova řada (st >= 10)."""
    z = statistics.NormalDist().inv_cdf(.975)
    return z + (z**3 + z) / (4 * st) + (5 * z**5 + 16 * z**3 + 3 * z) / (96 * st**2)

def interval(y, skupiny):
    """Podíl a 95% Wilsonův interval s účinným počtem podle shluků vlastníků."""
    n, p = len(y), sum(y) / len(y)
    s = collections.defaultdict(float)
    for a, g in zip(y, skupiny): s[g] += a - p
    G = len(s); v = G / (G - 1) * sum(x * x for x in s.values()) / n**2
    velikosti = collections.Counter(skupiny).values()
    deff = max(1.0, v / (p * (1 - p) / n)) if 0 < p < 1 else sum(m * m for m in velikosti) / n
    ne, q = n / deff, kvantil_t(max(10, n * n / sum(m * m for m in velikosti) - 1))  # účinný počet vlastníků, ne prostý
    st = (p + q * q / (2 * ne)) / (1 + q * q / ne)
    h = q / (1 + q * q / ne) * math.sqrt(p * (1 - p) / ne + q * q / (4 * ne * ne))
    return p, max(0.0, st - h), min(1.0, st + h)

def zaver(d, h): return "obvykle se naplní" if d > .75 else "většinou se nenaplní" if h < .5 else "mezi tím nebo nerozhodnuto"

def proc_jela(f, t, I):
    k = lambda y: cislo(I[y].get(f, {}).get("landfill_capacity"))
    a, b = k(2011), [k(y) for y in range(t, t + 3) if k(y)]
    return "nelze určit" if not a or not b else "rozšíření" if b[-1] >= 1.05 * a else "kapacita nevzrostla"

def spocitej(v, vlast, I, T):
    s = {f: stav(f, t, I, T) for f, t in v}; g = [vlast[f] for f, _ in v]; o = {"skladek": len(v), "neznamych": sum(x is None for x in s.values())}
    for jm, nahrada in (("nezname_zavrene", 1), ("nezname_otevrene", 0)):
        p, d, h = interval([nahrada if s[f] is None else int(s[f]) for f, _ in v], g)
        o[jm] = {"podil": p, "dolni": d, "horni": h, "zaver": zaver(d, h)}
    a, b = o["nezname_zavrene"]["zaver"], o["nezname_otevrene"]["zaver"]
    o["zaver"] = a if a == b else "nerozhodnuto: závisí na neznámých skládkách"
    o["jely_dal"] = dict(collections.Counter(proc_jela(f, t, I) for f, t in v if s[f] is False))
    return o

def umela(rng, velikosti, p, podob, chybi=0.0):
    """Umělé výkazy: vlastník má vlastní sklon (beta rozdělení), v průměru p."""
    I = {y: {} for y in range(2011, KONEC + 1)}; T = {y: {} for y in range(2011, KONEC + 1)}; v, vl, f = [], {}, 0
    k = (1 - podob) / podob
    for g, m in enumerate(velikosti):
        pg = rng.betavariate(p * k, (1 - p) * k)
        for _ in range(m):
            f += 1; t = rng.randint(2012, 2021); zavre = rng.random() < pg; ticho = rng.random() < chybi
            for y in range(2011, KONEC + 1):
                if ticho and y > 2012: break
                konec = zavre and y > t + 1
                T[y][f] = 0.0 if konec else rng.uniform(5e4, 2e5)
                I[y][f] = {"is_landfill_open": "N" if konec else "Y", "landfill_capacity": "1000000"}
            v.append((f, t)); vl[f] = g
    return v, vl, I, T

def test():
    # hraniční případy určení stavu
    I = {y: {} for y in range(2011, 2024)}; T = {y: {} for y in range(2011, 2024)}; T[2011] = {f: 1000.0 for f in range(1, 8)}
    T[2017] = {1: 10.0, 2: 10.1, 6: 500.0}; I[2016][3] = {"is_landfill_open": "N"}; T[2020][4] = 900.0; I[2016][4] = I[2016][3]
    I[2016][6] = I[2016][3]; I[2018][7] = {"is_landfill_open": "N"}
    assert [stav(f, 2015, I, T) for f in range(1, 8)] == [True, False, True, False, None, False, None]
    c = lambda b: {2011: {1: {"landfill_capacity": "100"}}, 2015: {}, 2016: {}, 2017: {1: {"landfill_capacity": b}}}
    assert [proc_jela(1, 2015, c(b)) for b in ("105", "104", None)] == ["rozšíření", "kapacita nevzrostla", "nelze určit"]
    # velikosti skupin vlastníků ze skutečného výběru za rok 2011 (o zavření nic neříkají)
    z = {r["facility_id"]: r for r in nacti("zarizeni", 2011)}; w = vyber(info(2011), tuny(2011))
    vel = list(collections.Counter(vlastnik(z[f]["parent_company"]) or f for f, _ in w).values())
    out, N = {"skupin": len(vel), "pokusu": 1000}, 1000
    for podob in (.05, .2):
        for p in (.25, .5, .75, .9):
            rng = random.Random(20261224); kryti = soucet = 0
            for _ in range(N):
                r = spocitej(*umela(rng, vel, p, podob))["nezname_otevrene"]
                kryti += r["dolni"] <= p <= r["horni"]; soucet += r["podil"]
            out[f"podil {p}, podobnost {podob}"] = {"pokryti": kryti / N, "posun_bodu": round(100 * (soucet / N - p), 2)}
    b = spocitej(*umela(random.Random(1), vel, .5, .2, chybi=.1)); assert b["neznamych"] > 0 and b["nezname_zavrene"]["podil"] > b["nezname_otevrene"]["podil"]
    a = [x for x in out.values() if isinstance(x, dict)]
    out["P8"] = all(x["pokryti"] >= .92 and abs(x["posun_bodu"]) <= 1 for x in a)
    (KOREN / "vysledky/test_hlavni.json").write_text(json.dumps(out, indent=1, ensure_ascii=False)); print(json.dumps(out, indent=1, ensure_ascii=False))

def ostry():
    if not (KOREN / "SCHVALENO").is_file(): sys.exit("ZAMČENO: chybí skladky/SCHVALENO, ostrý běh se nespustí.")
    I = {y: info(y) for y in range(2011, KONEC + 1)}; T = {y: tuny(y) for y in range(2011, KONEC + 1)}
    z = {r["facility_id"]: r for r in nacti("zarizeni", 2011)}; v = vyber(I[2011], T[2011])
    o = spocitej(v, {f: vlastnik(z[f]["parent_company"]) or f for f, _ in v}, I, T)
    pozde = [f for f, r in I[2011].items() if r["is_landfill_open"] == "Y" and (cislo(r["estimated_yr_of_lndfil_closure"]) or 0) > 2050 and T[2011].get(f, 0) > 0]
    s = [stav(f, KONEC - 2, I, T) for f in pozde]
    o["falesny_test_po_2050"] = {"skladek": len(s), "prestalo": s.count(True), "neznamych": s.count(None)}
    (KOREN / "vysledky/hlavni.json").write_text(json.dumps(o, indent=1, ensure_ascii=False)); print(json.dumps(o, indent=1, ensure_ascii=False))

if __name__ == "__main__": test() if sys.argv[1:] == ["--test"] else ostry()
