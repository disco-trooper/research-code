"""T2: los 60 polí ze shody dvou modelů proti programu a jejich výřezy bez stupňů. Stupně se nevypisují."""
import csv, gzip, json, random, sys, pathlib
K = pathlib.Path(sys.argv[1]); sys.path.insert(0, str(K / "kod")); OUT = pathlib.Path(sys.argv[2])
from PIL import Image, ImageDraw, ImageFont
from davky import V, zitra
from pravidla import radky, zaznamy
R = list(csv.DictReader(gzip.open(K / "vysledky/cteni-ostre.csv.gz", "rt")))
S = [r for r in R if r["program"] != r["konecne"] and r["druhe"] == r["treti"] == r["konecne"] and r["konecne"] in ("0", "1", "2") and r["kontrolni"] == "0"]
print("polí", len(S), {o: sum(r["obdobi"] == o for r in S) for o in "12"}, "program nic", sum(r["program"] == "" for r in S))
rnd = random.Random(20261227); los = [(o, *k) for o in "12" for k in rnd.sample(sorted((r["den"], r["oblast"]) for r in S if r["obdobi"] == o), 30)]
rnd.shuffle(los); json.dump(los, open(OUT / "los.json", "w")); f = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24)
arch, y, n = None, 0, 0; cele = []
for i, (o, d, ob) in enumerate(los, 1):
    m = None
    for p in ("vis", "barva"):
        for s in "ab":
            mi = {}; zaznamy(radky(V / f"{d}-{s}.{p}.txt", s == "a"), mi)
            if ob in mi and m is None: m = (s, *mi[ob])
    if m is None: cele.append((i, d, ob, zitra(d))); continue
    s, y0, y1, x0, x1 = m; k = Image.open(V / f"{d}-{s}.jpg"); W, H = k.size; k = k.crop((max(0, int(x0*W)-25), max(0, int(y0*H)-45), min(W, int(x1*W)+40), min(H, int(y1*H)+45)))
    if k.width > 1100: k = k.resize((1100, int(k.height*1100/k.width)), Image.LANCZOS)
    if arch is None or y + k.height + 34 > 1500:
        if arch: arch.save(OUT / f"a{n:02d}.png")
        n += 1; arch, y = Image.new("RGB", (1110, 1500), "white"), 0
    ImageDraw.Draw(arch).text((4, y+2), f"#{i}  {d} {ob}  tomorrow={zitra(d)}", fill="blue", font=f); arch.paste(k, (0, y+30)); y += k.height + 36
arch.save(OUT / f"a{n:02d}.png"); print("archů", n, "celé listy", cele)
