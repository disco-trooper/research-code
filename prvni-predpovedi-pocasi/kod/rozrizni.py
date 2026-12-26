"""Rozřízne listy ostrého běhu podle data/ostra/rez.csv (datum, mesic, strana, rez, vlevo; rez = podíl výšky, kde začíná předpověď).
Výřez nemá datum a dostane náhodné číslo. Předpověď se řeže jen u vylosovaných dnů, měření u všech listů."""
import csv, json, random, subprocess
from pathlib import Path
from PIL import Image
K = Path(__file__).resolve().parent.parent; D = K / "data" / "ostra"; O = D / "vyrezy"; O.mkdir(parents=True, exist_ok=True)
S = list(csv.DictReader((D / "rez.csv").open())); los = {r["datum"]: r["skupina"] for r in csv.DictReader((K / "losovani.csv").open())}
c = random.Random(4).sample(range(10000, 100000), 2 * len(S)); klic = {}; cele = []
for i, r in enumerate(S):
    m, p = f"m{c[2*i]}", f"p{c[2*i+1]}"; klic[m] = r["datum"]; chci = r["datum"] in los and r.get("pouzit", "1") == "1"
    if chci: klic[p] = r["datum"]; cele += [p] if r["vlevo"] == "1" else []
    if (O / f"{m}.png").exists() and (not chci or (O / f"{p}.png").exists()): continue
    subprocess.run(["pdftoppm", "-r", "150", "-f", r["strana"], "-l", r["strana"], "-png", "-singlefile", K / "data" / f"DWR_{r['mesic']}.pdf", D / "strana"], check=True)
    im = Image.open(D / "strana.png").convert("RGB"); w, h = im.size; z = float(r["rez"])
    if chci: im.crop((0, int((z - .004) * h), w, h)).save(O / f"{p}.png")
    im.crop((0, int(.05 * h), w, int(z * h))).save(O / f"{m}.png")
(D / "klic.json").write_text(json.dumps(klic, indent=1)); (O / "cele.json").write_text(json.dumps(cele))
