"""Porovnání ručně přepsaných protokolů (data/protokoly.json) s vylosovaným číslem v registru. Bez vazby na starosty."""
import json, difflib, unicodedata, re
from itertools import product
import numpy as np
from scipy.optimize import linear_sum_assignment
from spolecne import *
def norm(s):
    s = "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")
    s = re.sub(r"sdruzeni (nezavislych )?kandidatu|obcanska demokraticka strana", lambda m: "ods" if m[0].startswith("obc") else "", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()
sim = lambda a, b: difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()
P = json.loads((KOREN/"data/protokoly.json").read_text()); S = {r: strany_s_cislem(r) for r in (2022, 2026)}; vys = []
for p in P:
    s = S[p["rok"]].filter(pl.col.KODZASTUP == p["KODZASTUP"])
    if "DATUMVOLEB" in s.columns: s = s.filter(pl.col.DATUMVOLEB == "20220923")
    R = s.select("NAZEVCELK","ZKRATKAO30","POR_STR_HL").rows()
    C = np.array([[max(sim(x["nazev"], n or ""), sim(x["nazev"], z or "")) for n, z, _ in R] for x in p["strany"]])
    i, j = linear_sum_assignment(-C)
    rozdil = [(p["strany"][a]["nazev"], R[b][0]) for a, b in zip(i, j) if p["strany"][a]["cislo"] != int(R[b][2])]
    slabe = [(p["strany"][a]["nazev"], R[b][0], round(C[a, b], 2)) for a, b in zip(i, j) if C[a, b] < .6]
    ok = len(R) == len(p["strany"]) and not rozdil
    vys.append(dict(n=p["n"], rok=p["rok"], druh=p["druh"], stran=len(R), stran_protokol=len(p["strany"]), souhlasi=ok)); print(p["n"], p["rok"], len(R), "OK" if ok else "NESOUHLASÍ", rozdil, "slabá shoda názvu:" if slabe else "", slabe or "")
n = len(vys); nes = sum(not v["souhlasi"] for v in vys)
print(f"porovnáno {n} (z toho protokolů {sum(v['druh'].startswith('prot') for v in vys)}), nesouhlasí {nes}")
(KOREN/"vysledky/protokoly_porovnani.json").write_text(json.dumps(dict(porovnano=n, nesouhlasi=nes, mest=len({v['n'] for v in vys})), ensure_ascii=False, indent=1))
