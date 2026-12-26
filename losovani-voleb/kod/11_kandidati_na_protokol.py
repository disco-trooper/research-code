"""Které stažené texty vypadají jako protokol: zmínka o losování + názvy stran daného města z registru."""
import json, re, unicodedata
from spolecne import *
def norm(s):
    s = "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "", s)
kody = {m["poradi"]: m["KODZASTUP"] for m in json.loads((KOREN/"data/vyber_50_mest.json").read_text())["mesta"]}
def nazvy(kod, rok):
    s = strany(rok).filter(pl.col.KODZASTUP == kod); s = s.unique("OSTRANA")
    return s.select("NAZEVCELK","ZKRATKAO30").rows()
if __name__ == "__main__":
    vse = {r: strany(r) for r in (2022, 2026)}
    for n, kod in kody.items():
        f = KOREN/f"data/weby/{n}.json"
        if not f.exists(): continue
        d = json.loads(f.read_text()); T = [("S", s["url"], s["titul"], s["text"]) for s in d["stranky"]]
        for k in d["dokumenty"]:
            t = KOREN/"data/weby/dok"/(k["soubor"]+".txt")
            if t.exists(): T.append(("D", k["soubor"]+" "+k["url"], k["text"], t.read_text()))
        videno = set(); r = []
        for typ, u, tit, t in T:
            if not t or len(t) > 300000: continue
            nt = norm(t); h = hash(nt)
            if h in videno: continue
            videno.add(h)
            for rok, S in vse.items():
                N = S.filter(pl.col.KODZASTUP == kod).unique("OSTRANA").select("NAZEVCELK","ZKRATKAO30").rows()
                m = sum(norm(a or "x!")[:40] in nt or norm(b or "x!") in nt for a, b in N)
                if m >= max(2, .6*len(N)) and str(rok) in t: r.append((typ, rok, f"{m}/{len(N)}", "los" if "losov" in nt else "-", "podani" if re.search(r"(podan|dorucen|predlozen)[a-z]*(dne|\d)", nt) else "", len(t), tit[:60], u[:150]))
        print(f"## {n} {d['mesto']}"); [print("   ", *x, sep=" | ") for x in sorted(r, key=lambda x: (x[3]!="los", -x[1]))[:9]]
