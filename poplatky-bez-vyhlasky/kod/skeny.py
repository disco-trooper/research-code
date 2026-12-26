# /// script
# dependencies = ["protego", "lxml"]
# ///
"""Skenované PDF bez textu znovu stáhne a přečte OCR (první 4 strany).

nice -n 15 uv run poplatky-obci/kod/skeny.py ces
"""
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from weby import D, get

os.environ["OMP_THREAD_LIMIT"] = "2"
weby = json.load(open(D / "weby.json"))
for k, w in weby.items():
    s = w["stranky"] + w.get("hledani", {}).get("stranky", [])
    adr = D / "skeny" / k
    for n, u in enumerate(dict.fromkeys(x["url"] for x in s if x.get("znaku", 99) < 40)):
        cil = adr / f"{n:02d}.txt"
        if cil.exists():
            continue
        adr.mkdir(parents=True, exist_ok=True)
        time.sleep(1.5)
        try:
            _, _, b, _ = get(u, 25_000_000)
        except Exception as e:
            print(k, "chyba", str(e)[:80])
            continue
        t = ""
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            if b[:4] == b"%PDF":
                (p / "a.pdf").write_bytes(b)
                subprocess.run(["pdftoppm", "-r", "200", "-gray", "-l", "4", "-png", p / "a.pdf", p / "s"], capture_output=True)
            elif b[:3] == b"\xff\xd8\xff" or b[:4] == b"\x89PNG":
                (p / "s1.png").write_bytes(b)
            elif b[:4] == b"\xd0\xcf\x11\xe0":  # starý .doc, macOS textutil
                (p / "a.doc").write_bytes(b)
                t = subprocess.run(["textutil", "-convert", "txt", "-stdout", p / "a.doc"], capture_output=True).stdout.decode("utf8", "replace")
            for o in sorted(p.glob("s*.png")):
                t += subprocess.run(["tesseract", o, "-", "-l", sys.argv[1]], capture_output=True).stdout.decode("utf8", "replace")
        cil.write_text(f"{u}\n{t}")
    print(k, len(list(adr.glob("*.txt"))) if adr.exists() else 0, flush=True)
