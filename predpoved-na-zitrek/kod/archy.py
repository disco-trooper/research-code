"""Použití: archy.py KOLO (1, 2, …). Archy k ručnímu čtení: výřezy odstavců sporných polí a náhodných kontrolních polí, zamíchané a bez stupně programu.
Pole, jejichž odstavec program nenašel, jdou do seznamu listů k prohlédnutí celých."""
import json, random, pathlib, csv, sys
from PIL import Image, ImageDraw, ImageFont
from pravidla import radky, zaznamy
Z = pathlib.Path(__file__).resolve().parent.parent; V = Z / "data/vyrezy"; A = Z / "data/archy"
if __name__ == "__main__":
    A.mkdir(exist_ok=True); [f.unlink() for f in A.glob("*")]
    stroj = json.load(open(Z / "data/stroj.json")); los = {r["den"].replace("-", ""): r for r in csv.DictReader(open(Z / "losovani.csv"))}
    mimo = {d for d, r in los.items() if r["den"] <= "1902-03-16" and __import__("datetime").date.fromisoformat(r["den"]).weekday() == 6}
    kolo = int(sys.argv[1]); hotovo = set()          # co už bylo čteno v dřívějších kolech, se nečte znovu
    for k in range(1, kolo): hotovo |= {(x["den"], o) for x in json.load(open(Z / f"data/archy-{k}.json"))["klic"] for o, _ in x["pole"]}
    r = random.Random(20261224 + kolo); ukoly, cele, ciste = [], {}, {"1": [], "2": []}
    for d, v in stroj.items():
        if d in mimo: continue
        mi = {}
        for s in "ab":
            for pri in ("vis", "barva"):
                m = {}; zaznamy(radky(V / f"{d}-{s}.{pri}.txt", s == "a"), m)
                for o, x in m.items(): mi.setdefault(o, (s, *x))
        for o, sp in v["sporne"].items():
            if (d, o) in hotovo: continue
            if sp and o not in mi or "bez času" in sp: cele.setdefault(d, []).append(o)
            elif sp: ukoly.append((d, o, "S", mi[o]))
            else: ciste[los[d]["obdobi"]].append((d, o, "K", mi[o]))
    if "vse2" in sys.argv: ukoly += ciste["2"]      # kontrola nevyšla pod 3 %: v období 2 se očima čte všechno
    else: ukoly += r.sample(ciste["1"], 80) + r.sample(ciste["2"], 80)
    # společný odstavec více oblastí se ukáže jednou
    sk = {}
    for d, o, t, m in ukoly: sk.setdefault((d, m), []).append((o, t))
    sk = list(sk.items()); r.shuffle(sk); klic, im, y, n, sl = [], None, 0, 0, 0
    pis = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22); S, H = 780, 1560
    def uloz():
        if im: im.save(A / f"arch{n:02d}.png")
    for i, ((d, (s, y0, y1, x0, x1)), ot) in enumerate(sk, 1):
        a = Image.open(V / f"{d}-{s}.jpg"); W, Hh = a.size
        k = a.crop((max(0, int(x0 * W) - 25), max(0, int(y0 * Hh) - 4), min(W, int(x1 * W) + 40), min(Hh, int(y1 * Hh) + 6)))
        z = min(1, S / 1385 * 1.02, S / k.width); k = k.resize((int(k.width * z), int(k.height * z)), Image.LANCZOS)
        dt_ = __import__("datetime").date(int(d[:4]), int(d[4:6]), int(d[6:]))
        zit = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()[(dt_.weekday() + 1) % 7]
        if im is None or y + k.height + 30 > H:
            if im and sl == 0: sl, y = 1, 0
            else: uloz(); n += 1; im = Image.new("RGB", (2 * S + 8, H), "white"); y = sl = 0
        x = sl * (S + 8)
        ImageDraw.Draw(im).text((x + 4, y + 2), f"{i}: {' '.join(o for o, _ in ot)}   zítra = {zit}", fill="blue", font=pis)
        im.paste(k, (x, y + 26)); y += k.height + 32; klic.append(dict(c=i, den=d, pole=ot))
    uloz(); json.dump(dict(klic=klic, cele=cele, mimo=sorted(mimo)), open(Z / f"data/archy-{kolo}.json", "w"))
    print("odstavců", len(sk), "archů", n, "listů celých", len(cele), sum(map(len, cele.values())), "mimo", len(mimo))
