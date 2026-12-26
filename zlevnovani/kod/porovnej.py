"""Porovná dvě čtení, roční tabulku s měsíční a Eurostat se švédským úřadem. Tempa položek nevypisuje, jen rozdíly."""
import json
import numpy as np
import data as d, jadro as j, zkouska as z

C = json.loads((d.DATA / "cteni2.json").read_text())
R = {"spotrebitel": d.spotrebitel(d.eurostat("prc_hicp_aind")[0]), "vyrobce": d.vyrobce(d.eurostat("sts_inppd_a")[0])}
ven = {}
tempo = lambda o, a, b: np.log(o[b] / o[a]) / (b - a) * 100
for jm, D in R.items():
    A = D.set_index(["geo", "polozka"]); shod = cel = 0; roz = []
    for kl, o in C[jm]["rocni"].items():
        rada, mes = A.loc[tuple(kl.split())], C[jm]["mesicni"][kl]
        for rok in d.ROKY[jm]:
            cel += 1; shod += abs(rada[rok] - o.get(str(rok), np.nan)) < 1e-9
        m = {rok: np.mean([mes[f"{rok}-{i:02d}"] for i in range(1, 13)]) if all(f"{rok}-{i:02d}" in mes for i in range(1, 13)) else np.nan
             for rok in j.HRANICE[jm]}
        roz += [abs(tempo(rada, a, b) - tempo(m, a, b)) for a, b in zip(j.HRANICE[jm], j.HRANICE[jm][1:])]
    roz = np.array(roz)
    ven[jm] = {"hodnot": cel, "shodnych": int(shod), "temp": len(roz), "mesicni_chybi": int(np.isnan(roz).sum()),
               "do_0,1": int((roz <= .1).sum()), "nejvetsi_rozdil": round(float(np.nanmax(roz)), 3)}
E_, S = R["vyrobce"][R["vyrobce"].geo == "SE"].set_index("polozka"), C["svedsko"]
r, rad = [], set()
for p in E_.index.intersection(list(S)):
    for a, b in ((2000, 2012), (2012, 2025)):
        x = E_.loc[p]
        if x[a] > 0 and x[b] > 0 and str(a) in S[p] and str(b) in S[p]:
            r.append((p, abs(tempo(x, a, b) - np.log(S[p][str(b)] / S[p][str(a)]) / (b - a) * 100))); rad.add(p)
u = np.array([x[1] for x in r])
ven["svedsko"] = {"rad": len(rad), "temp": len(u), "do_0,3": int((u <= .3).sum()), "median": round(float(np.median(u)), 3),
                  "nad_0,3": [(p, round(float(x), 2)) for p, x in r if x > .3]}
(z.VYS / "cteni.json").write_text(json.dumps(ven, ensure_ascii=False, indent=1)); print(json.dumps(ven, ensure_ascii=False, indent=1))
