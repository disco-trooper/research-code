"""Šetrné stahování: jeden proud, pauza 2 s, mezipaměť v data/ (mimo git)."""
import hashlib, pathlib, time, urllib.error, urllib.request

KOREN = pathlib.Path(__file__).resolve().parent.parent
DATA = KOREN / "data"
PAUZA = 2.0
HLAVICKA = {"User-Agent": "vyzkum-kalendar/0.1 (soukroma nekomercni studie; 1 pozadavek za 2 s)"}
_posledni = 0.0


def stahni(url: str, slozka: str, pauza: float = PAUZA) -> str | None:
    """Vrátí text stránky, None při 404. Jiná chyba běh ukončí."""
    global _posledni
    cil = DATA / slozka / (hashlib.sha1(url.encode()).hexdigest()[:16] + ".txt")
    if cil.exists():
        return cil.read_text() or None
    time.sleep(max(0.0, pauza - (time.monotonic() - _posledni)))
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=HLAVICKA), timeout=60) as r:
            text = r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        text = ""
    finally:
        _posledni = time.monotonic()
    cil.parent.mkdir(parents=True, exist_ok=True)
    docasny = cil.with_suffix(".cast")
    docasny.write_text(text)
    docasny.replace(cil)  # po výpadku nezůstane půlka stránky
    return text or None
