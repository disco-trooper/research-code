"""Posun dne: u každé stanice porovná déšť ano/ne se sousedy po pětiletích při posunu -1, 0 a +1 dne.
Jen naměřený déšť, žádné předpovědi. Stanice s posunem má v části let nejvyšší shodu jindy než ve stejný den."""
import csv, datetime as dt, pathlib, urllib.request, time, json
import numpy as np
Z = pathlib.Path(__file__).resolve().parent.parent; D = Z / "data/stanice"
KAND = {"Washington": ["USW00093725"], "Baltimore": ["USW00013777"], "Atlantic City": ["USW00013724"],
        "Philadelphia": ["USW00013779"], "New York": ["USW00094728", "USC00305816"], "Buffalo": ["USC00301010"],
        "Norfolk/Hampton": ["USC00443713"], "Lynchburg": ["USC00445121"], "Richmond": ["USC00447196", "USC00448984"],
        "Cleveland": ["USC00331662"], "Toledo": ["USC00338366"], "Columbus": ["USC00331778"],
        "Pittsburgh": ["USC00367863"], "Chicago": ["USW00014881"], "Marietta": ["USC00334929"], "Harrisburg": ["USC00363711"],
        "Creston WV": ["USC00462054"], "Buckhannon": ["USC00461220"], "Binghamton": ["USW00014798"], "Lockport": ["USC00304844"]}
T0 = dt.date(1896, 1, 1); N = (dt.date(1941, 7, 31) - T0).days + 1

def rada(i):
    f = D / f"{i}.csv"
    if not f.exists():
        urllib.request.urlretrieve(f"https://noaa-ghcn-pds.s3.amazonaws.com/csv/by_station/{i}.csv", f); time.sleep(1)
    a = np.full(N, np.nan)
    for r in csv.reader(open(f)):
        if r[2] == "PRCP" and not r[5]:
            k = (dt.date(int(r[1][:4]), int(r[1][4:6]), int(r[1][6:])) - T0).days
            if 0 <= k < N: a[k] = float(r[3]) > 2.54   # víc než 0,01 palce
    return a

def shoda(a, b, l):
    """korelace a[t] s b[t+l]"""
    x, y = (a[:N-l], b[l:]) if l >= 0 else (a[-l:], b[:N+l])
    m = ~np.isnan(x) & ~np.isnan(y)
    return np.corrcoef(x[m], y[m])[0, 1] if m.sum() > 300 else np.nan

if __name__ == "__main__":
    R = {f"{n} {i}": rada(i) for n, l in KAND.items() for i in l}
    ref = [k for k in R if k.split(" US")[0] in ("Washington", "Baltimore", "Philadelphia", "New York", "Atlantic City", "Cleveland", "Buffalo", "Pittsburgh")]
    okna = [((dt.date(y, 1, 1) - T0).days, min(N, (dt.date(y + 5, 1, 1) - T0).days)) for y in range(1896, 1941, 5)]
    for k, a in R.items():
        out = []
        for p, q in okna:
            s = np.zeros((3,)); 
            v = []
            for r in ref:
                if r == k: continue
                aa = np.full(N, np.nan); aa[p:q] = a[p:q]
                v.append([shoda(aa, R[r], l) for l in (-1, 0, 1)])
            v = np.array(v); 
            out.append("  -  " if np.isnan(v).all() else "/".join(f"{x*100:.0f}" for x in np.nanmean(v, axis=0)))
        u = [100 * np.mean(~np.isnan(a[:5478])), 100 * np.mean(~np.isnan(a[11169:]))]
        print(f"{k:32s} úplnost {u[0]:3.0f} {u[1]:3.0f} | " + "  ".join(out))
