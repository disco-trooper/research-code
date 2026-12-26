"""Zadání pro čtenáře ostrého běhu. davky.py cteni2 KOLA: listy z prvních KOLA kol po 30 do data/plny/davky/D001.tsv …
davky.py cteni3 KOLA: archy výřezů polí, kde se program a druhé čtení liší nebo program odstavec nenašel, a 150 kontrolních polí z každého období."""
import csv, datetime as dt, glob, json, random, sys
from priprava import hotov, V, P, Z
DNY = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split(); OBL = "WAS MD NJ EPA ENY WNY VA OH".split()
def zitra(d): return DNY[(dt.date(int(d[:4]), int(d[4:6]), int(d[6:])).weekday() + 1) % 7]
def listy(kola): return [(r["den"].replace("-", ""), r["obdobi"]) for r in csv.DictReader(open(Z / "poradi.csv")) if int(r["kolo"]) <= kola]
def tsv(slozka):
    B = {}
    for f in sorted(glob.glob(str(P / slozka / "*.tsv"))):
        for r in csv.DictReader(open(f, encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE):
            k = (r["den"].strip(), r["oblast"].strip()); assert k not in B, ("dvakrát", k, f); assert k[1] in OBL and r["stupen"].strip() in ("0", "1", "2", "9", "-"), (k, r["stupen"], f)
            B[k] = None if r["stupen"].strip() == "-" else int(r["stupen"])
    return B
def program(dny):
    from cti import list_, sporne; out = {}
    for d in dny:
        v = {n: list_(V, d, p) for n, p in (("cista", ".vis.txt"), ("barva", ".barva.txt"))}
        for o in OBL: out[d, o] = (v["cista"][o][0] if v["cista"][o][0] is not None else v["barva"][o][0], bool(sporne(v, o)))
    return out
def kontrolni(A, B, ob):
    """náhodná pole, kde se program a druhé čtení shodly; 150 z každého období"""
    r = random.Random(20261228); out = set()
    for x in "12": s = sorted(k for k in A if ob[k[0]] == x and A[k][0] in (0, 1, 2) and A[k][0] == B.get(k)); out |= set(r.sample(s, min(150, len(s))))
    return out
if __name__ == "__main__":
    kola = int(sys.argv[2]); L = listy(kola); ob = dict(L); chybi = [d for d in ob if not hotov(d)]
    if chybi: print("bez rozpoznaného textu", len(chybi), chybi[:5]); raise SystemExit(1)
    if sys.argv[1] == "cteni2":
        D = P / "davky"; D.mkdir(exist_ok=True); hot = {l.split("\t")[0] for f in D.glob("D*.tsv") for l in open(f)}; nove = [d for d, _ in L if d not in hot]; n0 = len(list(D.glob("D*.tsv")))
        for i in range(0, len(nove), 30):
            with open(D / f"D{n0 + i//30 + 1:03d}.tsv", "w") as f:
                print("den\tzitra\tlevy\tpravy", file=f); [print(d, zitra(d), V / f"{d}-a.jpg", V / f"{d}-b.jpg", sep="\t", file=f) for d in nove[i:i+30]]
        print("dávek", len(list(D.glob("D*.tsv"))), "nových listů", len(nove))
    else:
        from PIL import Image, ImageDraw, ImageFont
        from pravidla import radky, zaznamy
        A = program(ob); B = tsv("cteni2"); chybi = [k for k in A if k not in B]
        if chybi: print("druhé čtení není úplné, chybí", len(chybi), "polí", chybi[:3]); raise SystemExit(1)
        C = kontrolni(A, B, ob); hot = {(a, b) for f in glob.glob(str(P / "archy/klic-*.json")) for a, b in json.load(open(f))["pole"]}
        pole = [k for k in A if (A[k][0] != B.get(k) or k in C) and k not in hot]
        if not pole: print("pro třetí čtení nepřibylo nic"); raise SystemExit
        random.Random(1).shuffle(pole); K = P / "archy"; K.mkdir(exist_ok=True); n0 = len(list(K.glob("arch*.png"))); S, H = 780, 1560
        pis = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22); im, y, sl, n, cele, c, radk = None, 0, 0, n0, [], 0, []
        misto = {}
        for d in {d for d, _ in pole}:
            for p in ("vis", "barva"):
                for s in "ab":
                    mi = {}; zaznamy(radky(V / f"{d}-{s}.{p}.txt", s == "a"), mi)
                    for o, x in mi.items(): misto.setdefault((d, o), (s, *x))
        for d, o in pole:
            if (d, o) not in misto: cele.append((d, o)); continue
            s, y0, y1, x0, x1 = misto[d, o]; k = Image.open(V / f"{d}-{s}.jpg"); W, Hh = k.size; k = k.crop((max(0, int(x0*W) - 25), max(0, int(y0*Hh) - 5), min(W, int(x1*W) + 40), min(Hh, int(y1*Hh) + 7))); z = min(1, S / 1420, S / k.width); k = k.resize((int(k.width*z), int(k.height*z)), Image.LANCZOS)
            if im is None or y + k.height + 30 > H:
                if im and sl == 0: sl, y = 1, 0
                else:
                    if im: im.save(K / f"arch{n:04d}.png")
                    n += 1; im = Image.new("RGB", (2*S + 8, H), "white"); y = sl = 0
            x = sl * (S + 8); ImageDraw.Draw(im).text((x + 4, y + 2), f"{d} {o}   tomorrow = {zitra(d)}", fill="blue", font=pis); im.paste(k, (x, y + 26)); y += k.height + 32
        if im: im.save(K / f"arch{n:04d}.png")
        json.dump(dict(pole=pole, cele=cele), open(K / f"klic-{(por := len(list(K.glob("klic-*.json"))) + 1):04d}.json", "w"))
        with open(K / f"cele-{por:04d}.tsv", "w") as f: print("den\toblast\tzitra\tlevy\tpravy", file=f); [print(d, o, zitra(d), V / f"{d}-a.jpg", V / f"{d}-b.jpg", sep="\t", file=f) for d, o in cele]
        print("polí", len(pole), "z", len(A), "archů", n - n0, "polí na celých listech", len(cele))
