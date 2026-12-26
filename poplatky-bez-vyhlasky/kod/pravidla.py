"""Jak často by pravidla pro konec zastavila zkoušku pouhou náhodou.

nice -n 15 uv run poplatky-obci/kod/pravidla.py
"""
from math import comb


def nejvys(k, n, p):
    return sum(comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k + 1))


print("R1: konec, když z 30 kandidátů jde rozhodnout nejvýš 9")
for p in (0.3, 0.4, 0.5, 0.6, 0.7):
    print(f"  skutečný podíl {p:.0%}: konec v {nejvys(9, 30, p):.1%} zkoušek")
print("R2: konec, když postup mylně označí aspoň 3 z 20 obcí s vyhláškou")
for p in (0.01, 0.02, 0.05, 0.15, 0.3):
    print(f"  skutečná chybovost {p:.0%}: konec v {1 - nejvys(2, 20, p):.1%} zkoušek")
print("R3: konec, když web zakáže přístup nebo chybí aspoň u 12 z 30 obcí")
for p in (0.1, 0.2, 0.3, 0.4):
    print(f"  skutečný podíl {p:.0%}: konec v {1 - nejvys(11, 30, p):.1%} zkoušek")
