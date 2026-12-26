"""Rozdělí třetí čtení na balíčky pro nová sezení: data/plny/balicky/T001.tsv … Nejdřív archy výřezů po 10, pak pole na celých listech po 40 listech.
Polohu výřezů počítá stejně jako davky.py a ověří ji na počtu archů. Balíček neříká, proč se pole čte ani co vyšlo v prvních dvou čteních."""
import csv, json
from PIL import Image
from davky import P, V, zitra
from pravidla import radky, zaznamy
if __name__ == "__main__":
    K = P / "archy"; klic = json.load(open(K / "klic-0001.json")); pole = [tuple(x) for x in klic["pole"]]; misto = {}
    for d in {d for d, _ in pole}:
        for p in ("vis", "barva"):
            for s in "ab":
                mi = {}; zaznamy(radky(V / f"{d}-{s}.{p}.txt", s == "a"), mi)
                for o, x in mi.items(): misto.setdefault((d, o), (s, *x))
    S, H = 780, 1560; y = sl = n = 0; r = []; cele = {}
    for d, o in pole:
        if (d, o) not in misto: cele.setdefault(d, []).append(o); continue
        s, y0, y1, x0, x1 = misto[d, o]; W, Hh = Image.open(V / f"{d}-{s}.jpg").size
        w = min(W, int(x1*W) + 40) - max(0, int(x0*W) - 25); h = min(Hh, int(y1*Hh) + 7) - max(0, int(y0*Hh) - 5); h = int(h * min(1, S / 1420, S / w))
        if n == 0 or y + h + 30 > H:
            if n and sl == 0: sl, y = 1, 0
            else: n += 1; y = sl = 0
        y += h + 32; r.append((n, d, o))
    assert n == len(list(K.glob("arch*.png"))) and sum(map(len, cele.values())) == len(klic["cele"]), (n, len(cele))
    B = P / "balicky"; B.mkdir(exist_ok=True); assert not list(B.glob("T*.tsv")), "balíčky už existují"; L = list(cele); bal = []
    for i in range(1, n + 1, 10): bal.append([(d, o, zitra(d), K / f"arch{a:04d}.png", V / f"{d}-a.jpg", V / f"{d}-b.jpg") for a, d, o in r if i <= a < i + 10])
    for i in range(0, len(L), 40): bal.append([(d, o, zitra(d), "-", V / f"{d}-a.jpg", V / f"{d}-b.jpg") for d in L[i:i+40] for o in cele[d]])
    for i, b in enumerate(bal, 1):
        with open(B / f"T{i:03d}.tsv", "w") as f: w = csv.writer(f, delimiter="\t", lineterminator="\n"); w.writerow("den oblast zitra arch levy pravy".split()); w.writerows(b)
    v = [(x[0], x[1]) for b in bal for x in b]; assert len(v) == len(set(v)) and set(v) == set(pole); print("balíčků", len(bal), "s archy", -(-n // 10), "polí", len(v))
