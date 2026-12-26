"""Stáhne stránky BBLD pro prvních N osob náhodného pořadí. Přerušený běh naváže."""
import csv, sys
from web import DATA, stahni


def vzorek(n: int) -> list[str]:
    """Prvních n osob s číslem BBLD ve tvaru GND (PLAN.md, Výběr 1)."""
    with open(DATA / "seznam.csv") as f:
        return [r["bbld"] for r in csv.DictReader(f) if r["bbld"].startswith("GND")][:n]


if __name__ == "__main__":
    n = int(sys.argv[1])
    print("chybí stránek:", sum(stahni(f"https://bbld.de/{c}", "bbld") is None for c in vzorek(n)))
