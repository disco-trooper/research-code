"""Zkouška: popis sad, laťka Z, váhy, násobek chyby a síla v umělých světech.
Skutečné S se nepočítá. Spuštění ze složky zlevnovani:
nice -n 15 uv run --no-project --with numpy --with pandas python kod/zkouska.py
"""
import functools, json, os, pathlib, sys, time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
import data as d, jadro as j, svety as sv

VYS = pathlib.Path(__file__).resolve().parent.parent / "vysledky"
ZNACKY = {}     # řady se zlomem nebo jinou definicí v hraničním roce, všech řad
DRUHY, STUPNE = ("skutečné tvary", "hladký"), (0., .25, .5, .75, 1.)


@functools.cache
def hlavni_sady():
    ven = []
    for jm, sada, f in (("spotrebitel", "prc_hicp_aind", d.spotrebitel), ("vyrobce", "sts_inppd_a", d.vyrobce)):
        D, zn = d.eurostat(sada); D = f(D)
        L, zeme, pol = d.kostka(D, d.ROKY[jm])
        ven.append((j.sada(L, d.ROKY[jm], pol, j.HRANICE[jm]), zeme))
        kl = D.set_index(["geo", "polozka"]).index; zn = zn.loc[D.index].set_index(kl)
        plne = [(zeme[g], pol[p]) for g, p in zip(*np.where(~np.isnan(L[0])))]
        ZNACKY[jm] = (int(zn.loc[plne, j.HRANICE[jm]].isin(["b", "d", "bd"]).any(axis=1).sum()), len(plne))
    return ven


def popis(jm, s, zeme):
    P = j.tempa(s.L, s.roky, j.obdobi(s.hranice))[:-1]
    v = j.slozky(P, P)[1]
    vz = sv.Vzor(s, np.random.default_rng(0))
    o = {"zemi": len(zeme), "polozek": len(s.polozky), "skupin": len(vz.jm), "rad": int(vz.maska.sum()), "se_znackou": ZNACKY[jm][0],
         "smerodatna_odchylka_spolecneho_tempa": np.sqrt(vz.vc[:-1]).round(2).tolist(),
         "smerodatna_odchylka_vlastniho_tempa_zeme": np.sqrt(vz.vn[:-1]).round(2).tolist(),
         "podil_5_nejsilnejsich": round(float(np.sort(v)[::-1][:5].sum() / v.sum()), 3), "latka": j.latka(s)}
    print(jm, json.dumps(o, ensure_ascii=False), flush=True)
    return o


def davka(a):
    """jedna dávka světů: S, chyba a věta; vahy None = jen S jednotlivých sad"""
    druh, S, semeno, n, vahy, k, Z = a
    rng = np.random.default_rng(semeno)
    vzory = [sv.Vzor(s, rng) for s, _ in hlavni_sady()]
    ven = []
    for _ in range(n):
        x = sv.svet(vzory, druh, S, rng)
        o = j.odhad(x, vahy or [1, 1])
        r = [o["S"], o["chyba"], *o["S_sad"]]
        if k:
            z = j.zaver(o, k, Z, j.odhad(x, vahy, tri=True), j.odhad(x, vahy, konec=2019))
            r += [z["kod"], z["interval"][0], z["interval"][1], z["padlo_stridani"], z["padlo_stale_tempo"], z["duvody"]]
        ven.append(r)
    return druh, S, ven


def svety_vse(ex, n, semeno, stupne=STUPNE, **kw):
    ul = [(dr, S, [semeno, a, b, c], n // 4, kw.get("vahy"), kw.get("k"), kw.get("Z"))
          for a, dr in enumerate(DRUHY) for b, S in enumerate(stupne) for c in range(4)]
    ven = {}
    for dr, S, r in ex.map(davka, ul):
        ven.setdefault((dr, S), []).extend(r)
    return ven


if __name__ == "__main__":
    t0, n = time.time(), int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    sady = hlavni_sady()
    P = {jm: popis(jm, *s) for jm, s in zip(j.HRANICE, sady)}
    with ProcessPoolExecutor(2) as ex:
        x = svety_vse(ex, n, 1, (.5,))
        sd = np.array([[np.std([r[2 + i] for r in x[dr, .5]]) for i in (0, 1)] for dr in DRUHY]).max(0)
        vahy = (1 / sd ** 2 / (1 / sd ** 2).sum()).round(3).tolist()
        Z = float(np.dot(vahy, [P[jm]["latka"]["Z"] for jm in P]))
        x = svety_vse(ex, n, 2, vahy=vahy)
        podil = {f"{dr}, S={S}": float(np.quantile([abs(r[0] - S) / r[1] for r in v], .95)) for (dr, S), v in x.items()}
        k = float(np.ceil(max(2., *podil.values()) * 100) / 100)
        zamek = {"vahy": vahy, "nasobek_chyby": k, "Z": round(Z, 3), "Z_sad": [round(P[jm]["latka"]["Z"], 3) for jm in P],
                 "otisky": d.otisky()}
        print("chyba S každé sady při S=0,5:", sd.round(3), "zámek:", json.dumps({a: b for a, b in zamek.items() if a != "otisky"}, ensure_ascii=False), flush=True)
        x = svety_vse(ex, n, 3, STUPNE + (round(Z, 3),), vahy=vahy, k=k, Z=zamek["Z"])
    sila = {}
    for (dr, S), v in x.items():
        o, m = np.array([r[0] for r in v]), len(v)
        kody = Counter(r[4] for r in v)
        sila[f"{dr}, S={S}"] = {
            "prumer": round(float(o.mean()), 3), "chyba": round(float(o.std()), 3),
            "pokryti": sum(r[5] <= S <= r[6] for r in v) / m, "nad_pul": sum(r[5] > .5 for r in v) / m, "pod_pul": sum(r[6] < .5 for r in v) / m,
            "padla_0": sum(r[7] for r in v) / m, "padlo_Z": sum(r[8] for r in v) / m,
            "nevime_nebo_bez_zaveru": (kody["nevíme"] + kody["bez závěru"]) / m,
            "duvody_bez_zaveru": {a: b / m for a, b in Counter(q for r in v for q in r[9]).items()},
            "vety": {a: b / m for a, b in kody.most_common()}}
        print(f"{dr}, S={S}", json.dumps(sila[f"{dr}, S={S}"], ensure_ascii=False), flush=True)
    if n >= 2000:
        (VYS / "zamek.json").write_text(json.dumps(zamek, ensure_ascii=False, indent=1))
        (VYS / "sila.json").write_text(json.dumps({"popis": P, "nasobky_95": podil, "svetu": n, "svety": sila}, ensure_ascii=False, indent=1))
    print(f"čas {time.time() - t0:.0f} s")
