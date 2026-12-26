"""Společné funkce: čtení GHCN-Daily, kalendář zkoušky, zakrytí skutečných dnů volna."""
from pathlib import Path
import numpy as np, datetime as dt

KOREN = Path(__file__).resolve().parent.parent
DATA, VYSL = KOREN / "data", KOREN / "vysledky"
OD, DO = dt.date(1931, 12, 1), dt.date(1940, 6, 26)
N = (DO - OD).days + 1
DNY = [OD + dt.timedelta(i) for i in range(N)]
MES = np.array([(d.year - 1931) * 12 + d.month - 12 for d in DNY])  # 0 = prosinec 1931
DEN = np.array([d.day for d in DNY])


def stanice():
    out = {}
    for l in open(DATA / "ghcnd-stations.txt", encoding="utf-8", errors="replace"):
        out[l[:11]] = (float(l[12:20]), float(l[21:30]), l[41:71].strip())
    return out


def nacti(sid):
    """(TMAX, TMIN) ve °C pro celé období; hodnoty s příznakem chyby (QFLAG) jsou NaN."""
    a = np.full((2, N), np.nan)
    vlajky = 0
    for l in open(DATA / "dly" / f"{sid}.dly"):
        y, m, el = int(l[11:15]), int(l[15:17]), l[17:21]
        if el not in ("TMAX", "TMIN") or not 1931 <= y <= 1940:
            continue
        for d in range(31):
            p = l[21 + 8 * d: 29 + 8 * d]
            v = int(p[:5])
            if v == -9999:
                continue
            i = (dt.date(y, m, d + 1) - OD).days
            if not 0 <= i < N:
                continue
            if p[6] != " ":
                vlajky += 1
                continue
            a[int(el == "TMIN"), i] = v / 10
    return a[0], a[1], vlajky


def zakryte():
    """Skutečné dny volna (6, 12, 18, 24, 30 a 1. březen). Zkouška je maže hned po načtení."""
    return np.isin(DEN, (6, 12, 18, 24, 30)) | np.array([d.month == 3 and d.day == 1 for d in DNY])


def vynechane():
    """31. dny a státní svátky (5. 12. až od roku 1936, kdy svátek vznikl)."""
    sv = {(1, 22), (5, 1), (5, 2), (11, 7), (11, 8)}
    return np.array([d.day == 31 or (d.month, d.day) in sv or
                     ((d.month, d.day) == (12, 5) and d.year >= 1936) for d in DNY])
