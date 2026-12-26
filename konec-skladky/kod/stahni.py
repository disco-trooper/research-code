"""Stáhne malé tabulky EPA Envirofacts (jeden proud, pauza 2 s). Data zůstávají v data/."""
import json, time, urllib.request, pathlib, sys
D = pathlib.Path(__file__).parent.parent / "data"; D.mkdir(exist_ok=True)
Z = "https://data.epa.gov/efservice/"
CIL = {"info": "HH_LANDFILL_INFO/REPORTING_YEAR/{}", "tuny": "HH_ANN_WASTE_DISPOSAL_QTY/REPORTING_YEAR/{}",
       "zarizeni": "PUB_DIM_FACILITY/YEAR/{}"}
def vezmi(cesta, soubor):
    if soubor.exists(): return
    r, od, krok = [], 0, 5000
    while True:
        with urllib.request.urlopen(f"{Z}{cesta}/rows/{od}:{od+krok-1}/JSON", timeout=280) as f:
            cast = json.load(f)
        r += cast; time.sleep(2)
        if len(cast) < krok: break
        od += krok
    d = soubor.with_suffix(".cast"); d.write_text(json.dumps(r)); d.replace(soubor); print(soubor.name, len(r), flush=True)
for a in sys.argv[1:]:
    t, rok = a.split(":"); vezmi(CIL[t].format(rok), D / f"{t}_{rok}.json")
