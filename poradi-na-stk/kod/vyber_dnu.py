"""Vylosuje 60 pracovních dnů 2022–2025 (15 na rok) z katalogu; u dnů zkoušky dohledá i soubor z přístrojů.

Katalog nemá seznam podle data, proto se datové sady otevírají v náhodném pořadí, dokud nejsou kvóty plné.
"""
import json
import random
import time
import urllib.request
from datetime import datetime
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
KATALOG = "https://istp.data.md.gov.cz/api/lkod"
ROKY = (2022, 2023, 2024, 2025)
NA_ROK, UCICI = 15, 5


def cti(url):
    for pokus in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return json.load(r)
        except OSError:
            time.sleep(5 * (pokus + 1))
    raise RuntimeError(url)


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    kes = DATA / "katalog.json"
    popis = json.loads(kes.read_text()) if kes.exists() else {}
    sady = sorted(cti(KATALOG)["datová_sada"])
    random.Random(20261224).shuffle(sady)
    dny = {r: [] for r in ROKY}
    for i, iri in enumerate(sady):
        if iri not in popis:
            d = cti(iri)
            popis[iri] = [d["název"]["cs"], d["distribuce"][0]["soubor_ke_stažení"]]
            time.sleep(0.15)
        nazev, url = popis[iri]
        if i % 100 == 0:
            print(i, {r: len(v) for r, v in dny.items()}, flush=True)
            kes.write_text(json.dumps(popis, ensure_ascii=False))
        if not nazev.startswith("Prohlídky vozidel"):
            continue
        den = datetime.strptime(nazev[-10:], "%d-%m-%Y")
        if den.year in dny and den.weekday() < 5 and len(dny[den.year]) < NA_ROK:
            dny[den.year].append([den.strftime("%Y-%m-%d"), url])
        if all(len(v) == NA_ROK for v in dny.values()):
            break
    kes.write_text(json.dumps(popis, ensure_ascii=False))
    vyber = [{"den": d, "url": u, "ucici": k < UCICI} for r in ROKY for k, (d, u) in enumerate(dny[r])]
    pristroje = {n[-10:]: u for n, u in popis.values() if n.startswith("Data z měř")}
    for v in vyber:
        v["pristroje"] = pristroje.get(datetime.strptime(v["den"], "%Y-%m-%d").strftime("%d-%m-%Y"))
    (DATA / "dny.json").write_text(json.dumps(vyber, indent=1))
    print("otevřeno sad", len(popis), "dnů", len(vyber), "s přístroji", sum(bool(v["pristroje"]) for v in vyber))


if __name__ == "__main__":
    main()
