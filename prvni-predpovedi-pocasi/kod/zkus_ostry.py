"""Zkouška celé cesty přepis → sestav.py → hlavni.py na UMĚLÝCH přepisech v dočasné kopii. Skutečná data se nečtou.
Vkládá: spory, [?] ze hřbetu, barevné opravy, „as next above“, Scarboro/Queenston, neděle bez listu, dělení krajů, tlak."""
import csv, json, shutil, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import umela as U
from jadro import *
from tlak import POLOHA
K = Path(__file__).resolve().parent.parent; T = Path(tempfile.mkdtemp(prefix="umele_")); D = T / "data" / "ostra"
for x in ("A", "B", "barvy", "vyrezy", "tlak"): (D / x).mkdir(parents=True)
shutil.copytree(K / "kod", T / "kod"); shutil.copy(K / "losovani.csv", T); (T / "vysledky").mkdir()
r = np.random.default_rng(5); v, O = U.pocasi(r, U.POCASI["zaklad"]); los = {x["datum"]: x["skupina"] for x in csv.DictReader((K / "losovani.csv").open())}; b16 = "N NNE NE ENE E ESE SE SSE S SSW SW WSW W WNW NW NNW".split()
b = lambda u: b16[int(np.round(u / 22.5)) % 16]; JM = {"scarborough": "Scarboro", "queenstown": "Queenston", "valentia": "Valencia", "capeclear": "Cape Clear"}
NAZ = dict(sever="Scotland", irsko="Ireland", stred="West Central", vychod="East Coast", jih="Southern", zapad="Western", jihozapad="S.W. England", jihovychod="S.E. England", severovychod63="North East", zapad63="West Coasts", jih63="South Coasts", jihovychod63="South East")
DEN = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split(); klic = {}; n = 0; pocet = dict(spor=0, barva=0, hrbet=0); pravda = {}
um = float(sys.argv[1]) if len(sys.argv) > 1 else .47; hlava = {}
for i, d in enumerate(DATA[:-3]):
    if np.isnan(O[i]).all(): continue
    f = f"m{i}"; klic[f] = str(d); R1 = [dict(station=JM.get(s, s.title()), dir="Z" if np.isnan(x) else b(x), force="0" if np.isnan(x) else "3", xforce="4", xdir="" if i < 400 else str(int(np.round((O[i - 1, j] if O[i - 1, j] == O[i - 1, j] else 90) / 11.25)) or 32)) for j, (s, x) in enumerate(zip(STANICE, O[i])) if s not in U.NIKDY] + [dict(station="Heligolnd", dir="N", force="2", xforce="", xdir="")]
    for q in "AB": (D / q / f"{f}.json").write_text(json.dumps(dict(rows=R1)))
    if los.get(str(d)) not in (("hlavni", "zaloha") if "--zaloha" in sys.argv else ("hlavni",)): continue
    f = f"p{i}"; klic[f] = str(d); RA, RB, bar = [], [], []
    for k in next(s for a, s in U.DOBY if i < a):
        ra, rb = dict(district=NAZ[k]), dict(district=NAZ[k])
        for z, s in ((1, "left"), (2, "right")):
            y = um * U.smer_kraje(v, i + z, k) + (1 - um) * U.smer_kraje(v, i, k) + .9 * r.normal(size=2); u = np.arctan2(y[1], y[0]) / R; t = f"{b(u - 45)} to {b(u + 45)}, fresh to strong - some rain"; ra[s] = rb[s] = t; x = r.random()
            if z == 1 and x < .12: rb[s] = "[?] to " + t.split(" to ")[1]; pocet["spor"] += 1
            elif z == 1 and x < .15: ra[s] = rb[s] = "[?] to " + t.split(" to ")[1]; pocet["hrbet"] += 1
            elif z == 1 and x < .25: bar.append(dict(district=NAZ[k], column=s, ink="red", original=f"{b(u - 90)} to {b(u)}", corrected=t.split(",")[0])); pocet["barva"] += 1
            elif x > .93 and RA: ra[s] = rb[s] = "As next above"
        RA.append(ra); RB.append(rb)
    nad = dict(left_heading=DEN[(d.weekday() + 1) % 7] + ".", right_heading=DEN[(d.weekday() + 2) % 7])
    for q, x in (("A", RA), ("B", RB)): (D / q / f"{f}.json").write_text(json.dumps(dict(rows=x, **nad)))
    (D / "barvy" / f"{f}.json").write_text(json.dumps(dict(corrections=bar, bodu=dict(cervena=.01 if bar else 0, modra=0))))
(D / "klic.json").write_text(json.dumps(klic)); (D / "vyrezy" / "cele.json").write_text("[]")
# tlak: rovina kolem 1010 hPa, jejíž spád dá společný vítr
for s in ("aberdeen", "leith", "ardrossan", "nairn", "shields", "liverpool", "valentia", "london", "dover", "plymouth", "portsmouth", "scarborough", "yarmouth"):
    la, lo = POLOHA[s]; L = ["SEF\t1.0.0", f"ID\t{s}", "Name\tx", f"Lat\t{la}", f"Lon\t{lo}", "Alt\t1", "Source\tx", "Link\t", "Vbl\tmslp", "Stat\tpoint", "Units\thPa", "Meta\t", "Year\tMonth\tDay\tHour\tMinute\tPeriod\tValue\tMeta"]
    for i, d in enumerate(DATA):
        g = -v[i].mean(0)[0], v[i].mean(0)[1]; L.append(f"{d.year}\t{d.month}\t{d.day}\t8\t0\t0\t{1010 + .01 * (g[0] * lo * 111.2 * np.cos(54 * R) + g[1] * (la - 54) * 111.2) + r.normal(0, .3):.3f}\t")
    (D / "tlak" / f"{s}.tsv").write_text("\n".join(L))
beh = lambda *a: subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True)
o = beh(T / "kod" / "sestav.py", D); print(o.stdout, o.stderr[-800:], "vloženo:", pocet)
P = {(x["vyrez"], x["kraj"], x["sloupec"]): x for x in csv.DictReader((D / "predpoved.csv").open())}; C = list(csv.DictReader((D / "clovek.csv").open()))
def clovek(chyb):
    with (D / "clovek.csv").open("w", newline="") as fo:
        w = csv.writer(fo); w.writerow(["vyrez", "kraj", "sloupec", "precteno"])
        for j, c in enumerate(C): w.writerow([c["vyrez"], c["kraj"], c["sloupec"], "N to E" if j < chyb and P[c["vyrez"], c["kraj"], c["sloupec"]]["stred"] != "45.0" else P[c["vyrez"], c["kraj"], c["sloupec"]]["text_a"]])
H = T / "kod" / "hlavni.py"; clovek(0); o = beh(H); print("bez souhlasu:", o.returncode, o.stderr.strip()); (T / "vysledky" / "SCHVALENO.txt").write_text("UMĚLÁ DATA")
clovek(12); o = beh(H); print("12 chyb člověka:", o.returncode, o.stderr.strip()); clovek(2)
o = beh(H, "--chyba"); print("--chyba:\n" + o.stdout, o.stderr[-600:]); o = beh(H); print("běh:", o.returncode, o.stderr[-600:])
if (T / "vysledky" / "HLAVNI.json").exists():
    j = json.loads((T / "vysledky" / "HLAVNI.json").read_text()); print(json.dumps({q: j[q] for q in ("zaver", "poznamky", "tlakova_kontrola", "setrvalost_135_pouzita", "setrvalost_135_vyrazena")}, ensure_ascii=False), {q: round(x, 1) for q, x in j["hlavni"]["podily"].items()}, "δ tlak", round(j["tlak"]["d"], 1), "varianty", {q: (round(x["d"], 1), x["zaver"]) for q, x in j["varianty"].items()}, "největší síla", j["nejvetsi_sila_od_minule_zpravy"]["zaver"] if isinstance(j["nejvetsi_sila_od_minule_zpravy"], dict) else j["nejvetsi_sila_od_minule_zpravy"], "2. den", j["druhy_den_8h"]["zaver"])
shutil.rmtree(T)
