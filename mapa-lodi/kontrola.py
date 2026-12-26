# /// script
# requires-python = ">=3.11"
# dependencies = ["rasterio", "numpy"]
# ///
"""Kontrola ropné vrstvy světové mapy lodí (Světová banka a MMF).

Použití: uv run kontrola.py ~/Downloads/ShipDensity_OilGas.zip

Dočasně rozbalí asi 10 GB, vypíše první nenulové hodnoty od jihu k severu
(v řádku od západu k východu) a dočasné soubory smaže.
"""
import sys, tempfile, zipfile

import numpy as np
import rasterio
from rasterio.windows import Window

KOLIK = 30
BLOK = 500

with tempfile.TemporaryDirectory() as tmp:
    print("Rozbaluji…")
    with zipfile.ZipFile(sys.argv[1]) as z:
        tif = z.extract(next(n for n in z.namelist() if n.lower().endswith(".tif")), tmp)
    with rasterio.open(tif) as mapa:
        nalezeno = []
        konec = mapa.height
        while konec > 0 and len(nalezeno) < KOLIK:
            zacatek = max(0, konec - BLOK)
            data = mapa.read(1, window=Window(0, zacatek, mapa.width, konec - zacatek))
            platne = data > 0
            for r in np.flatnonzero(platne.any(axis=1))[::-1]:
                for s in np.flatnonzero(platne[r]):
                    x, y = mapa.xy(zacatek + int(r), int(s))
                    nalezeno.append((y, x, int(data[r, s])))
            konec = zacatek
        print(f"\n{'šířka':>9} {'délka':>9} {'hodnota':>9}")
        for y, x, h in nalezeno[:KOLIK]:
            print(f"{y:9.3f} {x:9.3f} {h:9d}")
        print("\nJen hodnoty:", ", ".join(str(h) for _, _, h in nalezeno[:KOLIK]))
print("\nPráh modelu PyPSA-Eur: 400 × 8760 × 6 =", 400 * 8760 * 6)
