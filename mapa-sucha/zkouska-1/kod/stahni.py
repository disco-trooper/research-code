"""Stažení podkladů do data/ (mimo git). Jedna žádost naráz na server, s pauzou.
Použití: stahni.py jmena|mapa|pocasi|podpisy"""
import datetime as dt, json, random, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
ZACATEK, KONEC = dt.date(2000, 1, 4), dt.date(2026, 11, 24)
STATY = ("01 04 05 06 08 09 10 12 13 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 "
         "32 33 34 35 36 37 38 39 40 41 42 44 45 46 47 48 49 50 51 53 54 55 56").split()


def tydny():
    d = ZACATEK
    while d <= KONEC:
        yield d
        d += dt.timedelta(7)


def stahni(url, cil, pauza=0.5):
    if cil.exists():
        return True
    cil.parent.mkdir(parents=True, exist_ok=True)
    for pokus in range(3):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                obsah = r.read()
            cil.write_bytes(obsah)
            time.sleep(pauza)
            return True
        except urllib.error.HTTPError as e:
            if e.code == 404:
                print("404", cil.name, flush=True)
                return False
            print(e, url, flush=True)
        except OSError as e:
            print(e, url, flush=True)
        time.sleep(10 * (pokus + 1))
    return False


def jmena():
    for d in tydny():
        stahni(f"https://droughtmonitor.unl.edu/services/data/summary/xml/usdm_summary_{d:%Y%m%d}.xml",
               DATA / "souhrny" / f"{d:%Y%m%d}.xml")


def mapa():
    for s in STATY:
        stahni("https://usdmdataservices.unl.edu/api/StateStatistics/GetDroughtSeverityStatisticsByArea"
               f"?aoi={s}&startdate=1/1/2000&enddate=11/30/2026&statisticsType=1",
               DATA / "mapa" / f"{s}.csv", 1.0)


def pocasi():
    for r in range(1990, 2027):
        for m in range(1, 13):
            if (r, m) > (2026, 11):
                return
            for v in ("prcp", "tavg"):
                stahni("https://www.ncei.noaa.gov/data/nclimgrid-daily/access/averages/"
                       f"{r}/{v}-{r}{m:02d}-reg-scaled.csv", DATA / "pocasi" / f"{v}-{r}{m:02d}.csv")


def podpisy():
    """Z PDF mapy vezme jen řádky s autorem, PDF hned smaže; obrázek nikdo neotevře."""
    from spolecne import nacti_jmena
    j = nacti_jmena()
    rng = random.Random(20261224)
    dve = [d for d, a in j.items() if len(a) >= 2]
    jedno = [d for d, a in j.items() if len(a) == 1]
    vzorek = sorted(rng.sample(dve, min(100, len(dve))) + rng.sample(jedno, 30))
    cil = DATA / "podpisy.json"
    hotovo = json.loads(cil.read_text()) if cil.exists() else {}
    with tempfile.TemporaryDirectory() as tmp:
        for d in vzorek:
            k = f"{d:%Y%m%d}"
            if k in hotovo:
                continue
            p = Path(tmp) / f"{k}.pdf"
            if stahni(f"https://droughtmonitor.unl.edu/data/pdf/{k}/{k}_conus_text.pdf", p, 1.0):
                t = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True).stdout
                radky = [x.strip() for x in t.splitlines()]
                i = next((i for i, x in enumerate(radky) if x.lower().startswith("author")), None)
                hotovo[k] = radky[i:i + 6] if i is not None else []
                p.unlink()
            else:
                hotovo[k] = None
            cil.write_text(json.dumps(hotovo, ensure_ascii=False))


if __name__ == "__main__":
    {"jmena": jmena, "mapa": mapa, "pocasi": pocasi, "podpisy": podpisy}[sys.argv[1]]()
