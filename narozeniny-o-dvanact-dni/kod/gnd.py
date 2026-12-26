"""Záznamy GND z rozhraní SRU Německé národní knihovny, po dávkách (server na rychlé dotazy vrací 429)."""
from datumy import gnd_zaznamy
from web import stahni

ADRESA = ("https://services.dnb.de/sru/authorities?version=1.1&operation=searchRetrieve"
          "&query={}&recordSchema=MARC21-xml&maximumRecords=100")
DAVKA, PAUZA = 25, 60.0


def nacti(cisla: list[str]) -> dict[str, dict]:
    """Číslo GND (současné i dřívější) -> platný záznam. Nenalezená čísla ve výsledku chybějí."""
    cisla = sorted(set(cisla))
    ven = {}
    for i in range(0, len(cisla), DAVKA):
        cast = cisla[i:i + DAVKA]
        xml = stahni(ADRESA.format("%20or%20".join(f"nid%3D{c}" for c in cast)), "gnd", PAUZA)
        for z in gnd_zaznamy(xml or "<x/>"):
            ven |= {c: z for c in cast if c in z["cisla"]}
    return ven
