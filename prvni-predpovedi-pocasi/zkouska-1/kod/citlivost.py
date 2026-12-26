"""P9 přísněji: všechny kraje mají v jednom dni skoro stejný vítr a počasí drží déle. Ukáže, jak závisí nejmenší zachytitelný rozdíl na umělém počasí."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); import hlavni as H
K = Path(__file__).resolve().parent.parent; v = json.loads((K / "vysledky" / "prepisy-souhrn.json").read_text())["vstup_umela"]; out = {}
puv = H.pocasi
for jm, par in {"zaklad": (.45, 1.15, .75, .55), "kraje_shodne": (.45, 1.37, .1, .55), "kraje_shodne_delsi_pamet": (.7, 1.37, .1, .55)}.items():
    H.pocasi = lambda n, r, par=par: puv(n, r, par)
    for um in (0, .5):
        d = [H.souhrn(f - s["kombinace"], den, 2)["d"] for f, s, den in (H.jedno(H.umely_pokus(4, np.random.default_rng([5, i]), np.array(v["sirky"]), um, v["pouzitelnost"], v["chybi"])) for i in range(150))]
        out[f"{jm}, umění {um}"] = dict(chyba=round(float(np.std(d)), 2), mdd=round(2.8 * float(np.std(d)), 2))
(K / "vysledky" / "citlivost.json").write_text(json.dumps(out, ensure_ascii=False, indent=1)); print(json.dumps(out, ensure_ascii=False, indent=1))
