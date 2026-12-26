"""Všechny stránky zkoušky, jeden proud. Přerušený běh naváže stejným příkazem. Nic z obsahu nevypisuje."""
import csv, importlib
from gnd import nacti
from web import DATA, stahni

EEVA = "https://www.kirmus.ee/eeva/index.php?lang=de&do=autor&aid={}"
VZOREK, CIZINA, SPOLU = 300, 60, 60


def seznamy() -> tuple[list[str], list[str], list[tuple[str, str]]]:
    """Čísla GND hlavního vzorku, ciziny a dvojice (EEVA, GND)."""
    hlavni = [c[3:] for c in importlib.import_module("02_bbld").vzorek(VZOREK)]
    with open(DATA / "cizina.csv") as f:
        cizina = [r[0] for r in csv.reader(f)][:CIZINA]
    with open(DATA / "eeva.csv") as f:
        eeva = [(r[0], r[1]) for r in csv.reader(f)][:SPOLU]
    return hlavni, cizina, eeva


if __name__ == "__main__":
    hlavni, cizina, eeva = seznamy()
    for g in hlavni + cizina + [g for _, g in eeva]:
        stahni(f"https://bbld.de/GND{g}", "bbld")
    for e, _ in eeva:
        stahni(EEVA.format(e), "eeva")
    nacti(hlavni + cizina + [g for _, g in eeva])
    print("hotovo")
