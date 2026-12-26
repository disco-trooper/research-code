"""Vylosuje 30 + 30 úplných řad ke kontrole čtení (semínko 20261226). Hodnoty nevypisuje."""
import json, pathlib
import numpy as np
import zkouska as z
rng = np.random.default_rng(20261226); ven = {}
for (s, zeme), jm in zip(z.hlavni_sady(), ("spotrebitel", "vyrobce")):
    g, p = np.where(~np.isnan(s.L[0]))
    ven[jm] = sorted([zeme[g[i]], s.polozky[p[i]]] for i in rng.choice(len(g), 30, replace=False))
(pathlib.Path(z.VYS) / "vyber-cteni.json").write_text(json.dumps(ven))
print(ven)
