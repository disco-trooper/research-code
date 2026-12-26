"""Vybere 20 listů zkoušky podle plánu a vyrenderuje je do data/listy."""
import math, subprocess, json
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data"
V = {"1861_09": (.393, .853), "1861_10": (.291, .660), "1862_06": (.347, .618), "1862_11": (.275, .550),
     "1863_02": (.339, .830), "1863_05": (.412, .751), "1864_11": (.429, .643), "1864_12": (.104, .679),
     "1865_04": (.102, .800), "1866_05": (.065, .677)}
(D / "listy").mkdir(exist_ok=True)
for m, fr in V.items():
    pdf = D / f"DWR_{m}.pdf"
    n = int([l for l in subprocess.check_output(["pdfinfo", pdf], text=True).splitlines() if l.startswith("Pages")][0].split()[1])
    st = [math.ceil(f * n) for f in fr]
    print(m, "stran", n, "vybráno", st)
    for s in st:
        subprocess.run(["pdftoppm", "-r", "150", "-f", str(s), "-l", str(s), "-png", "-singlefile", pdf, D / "listy" / f"{m}_{s:02d}"], check=True)
