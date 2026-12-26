"""P6: 20 náhodných osob s celým datem v BBLD proti snímku tisku z roku 1970. Výpis bez jmen."""
import importlib, random, re, subprocess, time, urllib.request
from bbld import narozeni
from web import DATA, HLAVICKA, stahni

hlavni, _, _ = importlib.import_module("04_stahni_zkousku").seznamy()
kandidati = []
for g in hlavni:
    html = stahni(f"https://bbld.de/GND{g}", "bbld")
    b, s = narozeni(html), re.search(r'href="/dbbl/(\d+)/"', html)
    if s and (b["datum"] or b["stare"]):
        kandidati.append((g, int(s[1]), b))
print("s celým datem a snímkem:", len(kandidati), "z", len(hlavni))
for g, s, b in random.Random(20261224).sample(kandidati, 20):
    cil = DATA / "tisk" / f"s{s}.jpg"
    if not cil.exists():
        time.sleep(2)
        with urllib.request.urlopen(urllib.request.Request(f"https://bbld.de/media/dbbl/pages/Seite{s}.jpg", headers=HLAVICKA)) as r:
            cil.write_bytes(r.read())
    ocr = subprocess.run(["tesseract", cil, "-", "--psm", "1"], capture_output=True, text=True).stdout
    r, m, d = b["datum"] or b["stare"]
    nalez = re.search(rf".{{0,25}}\b{d}\s*[.,]?\s*(?:/\s*\d+\.?\s*)?{m}\s*[.,]\s*{r}.{{0,12}}", ocr.replace("\n", " "))
    print(g, s, b["druh"], (r, m, d), "| TISK:", nalez[0] if nalez else "strojem nenalezeno")
