"""Pole, jejichž odstavec program nenašel: hledá jméno oblasti kdekoli v rozpoznaném textu a vyřízne okolí; zbytek vypíše k prohlédnutí celých listů."""
import json, re, pathlib, datetime as dt
from PIL import Image, ImageDraw, ImageFont
from pravidla import radky, SMER
Z = pathlib.Path(__file__).resolve().parent.parent; V = Z / "data/vyrezy"; out = Z / "data/archy-cele"; out.mkdir(exist_ok=True); [f.unlink() for f in out.glob("*")]
import sys; sys.path.insert(0, str(Z / "kod")); from vysledekA import ctenia
A, S, moje, mimo = ctenia(); RX = {"OH": r"\b[O0Q]\w?[hb]?i[oa]\b(?! [Vv]al)", "MD": r"M\w{0,3}ylan|Marv?l|aryl", "NJ": r"Jers|ersey", "EPA": r"E\w+ern\s+P|nsylv", "ENY": r"tern\s+N\w+\s+Y|New York", "WNY": r"W\w+rn\s+N|New York", "VA": r"Virgin|irgini", "WAS": r"olumb|istrict"}
pis = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22); im, y, sl, n, S0 = None, 0, 0, 0, 780; zb = []; klic = []
def uloz():
    if im: im.save(out / f"c{n:02d}.png")
for (d, o), v in sorted(A.items()):
    if v[1] != "chybí" or d in mimo: continue
    kusy = []
    for s in "ab":
        for pri in ("vis", "barva"):
            for l in radky(V / f"{d}-{s}.{pri}.txt", s == "a"):
                if re.search(RX[o], l[4]) and (s == "b" or l[0] > .3) and not any(q == s and abs(l[0] - yy) < .03 for q, yy in kusy) and not re.search(r"FORECAST|valley|Valley|Lakes? E", l[4]): kusy.append((s, l[0]))
    e = dt.date(int(d[:4]), int(d[4:6]), int(d[6:])); zit = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()[(e.weekday() + 1) % 7]
    if not kusy: zb.append((d, o)); continue
    for s, yy in kusy[:4]:
        a = Image.open(V / f"{d}-{s}.jpg"); W, H = a.size; k = a.crop((0, int((yy - .022) * H), W, int((yy + .062) * H))); k = k.resize((S0, int(k.height * S0 / k.width)), Image.LANCZOS)
        if im is None or y + k.height + 30 > 1560:
            if im and sl == 0: sl, y = 1, 0
            else: uloz(); n += 1; im = Image.new("RGB", (2 * S0 + 8, 1560), "white"); y = sl = 0
        x = sl * (S0 + 8); ImageDraw.Draw(im).text((x + 4, y + 2), f"{d} {o}  zítra = {zit}", fill="blue", font=pis); im.paste(k, (x, y + 26)); y += k.height + 32
uloz(); print(n, "archů; celé listy:", zb)
