"""Třetí čtení v novém kontextu. Rozhodčí neví, že varianty jsou od modelů, ani která je čí; pořadí je náhodné.
  rozhodci.py <složka výřezů> <spory.json> <výstup.json> <model>
spory: [{"id","vyrez","misto","var":[text A, text B]}]"""
import json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from prepis2 import KONEC, dotaz
Z = '''This is part of a Victorian handwritten weather sheet. Two people read some places differently. Corrections in red ink count as the final text; struck-out letters do not count. At the left edge letters can be hidden in the binding: a reading with [?] is right when letters of a wind direction really cannot be seen. Only wind directions matter. SSW has two S strokes, SW one. Look at each place yourself before reading the two versions. For each place answer "1" or "2" for the correct version, or "0" if neither gives the right wind direction, and say how sure you are.
PLACES:
%s
Return {"answers":[{"n":1,"choice":"0|1|2","my_reading":"wind direction as you see it","sure":"yes|no"}]}. '''
vyr, spory, vys, model = Path(sys.argv[1]).resolve(), json.loads(Path(sys.argv[2]).read_text()), Path(sys.argv[3]), sys.argv[4]
H = json.loads(vys.read_text()) if vys.exists() else {}
vys.write_text(json.dumps(H, ensure_ascii=False, indent=1))      # i když žádný spor není
for f in sorted({s["vyrez"] for s in spory}):
    S = [s for s in spory if s["vyrez"] == f and s["id"] not in H]
    if not S: continue
    r = random.Random(f + model); por = [r.sample([0, 1], 2) for _ in S]
    t = "\n".join(f'{i+1}. {s["misto"]}: version 1 = "{s["var"][p[0]]}"; version 2 = "{s["var"][p[1]]}"' for i, (s, p) in enumerate(zip(S, por)))
    o = {int(a["n"]): a for a in dotaz(vyr / f"{f}.png", Z % t + KONEC, model)["answers"]}
    for i, (s, p) in enumerate(zip(S, por)):
        a = o.get(i + 1, {}); c = str(a.get("choice", "0"))
        H[s["id"]] = dict(volba=p[int(c) - 1] if c in ("1", "2") else None, cteni=a.get("my_reading"), jiste=a.get("sure"))
    vys.write_text(json.dumps(H, ensure_ascii=False, indent=1)); print(f, len(S), flush=True)
