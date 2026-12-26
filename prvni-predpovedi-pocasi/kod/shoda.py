"""Načtení přepisů a jejich shoda. Předpověď a skutečnost se tu nikdy nespojí."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from vitr import MINULE, bod, kraj, sloupec, stanice, vysec


def predpoved(sl, f):
    """{(výřez, kraj, sloupec): ((výseč, důvod), text)}; sloupec popisující minulost se vynechá."""
    p = Path(sl) / f"{f}.json"; j = json.loads(p.read_text()); out = {}; R = j["rows"]; leva = [str(r.get("left") or "") for r in R]; prava = [str(r.get("right") or "") for r in R]
    sloupce = [("left", leva)] if not any(x.strip() for x in prava) else [("left", leva), ("right", prava)]
    if len(sloupce) == 2 and MINULE.search(str(j.get("left_heading", ""))): sloupce = sloupce[1:]
    for s, tx in sloupce:
        for r, t in zip(R, sloupec(tx)):
            if k := kraj(r["district"]): out[f, k, s] = (vysec(t), t)
    return out


def mereni(sl, f):
    return {(f, s): r for r in json.loads((Path(sl) / f"{f}.json").read_text())["rows"] if (s := stanice(r["station"])) not in (None, "?")}


def norm(r, c):
    x = str(r.get(c) or ""); b = bod(x); y = re.sub(r"[^A-Z?]", "", x.upper())
    return b if b is not None else "Z" if y in ("Z", "CALM") else y


def nacti(sl, fs):
    P, M = {}, {}
    for f in fs: (P if f[0] == "p" else M).update((predpoved if f[0] == "p" else mereni)(sl, f))
    return P, M


def porovnej(a, b):
    (pa, ma), (pb, mb) = a, b; pole = sorted(set(pa) | set(pb))
    st = [q for q in sorted(set(ma) | set(mb)) if any(q in m and norm(m[q], "dir") != "" for m in (ma, mb))]
    return {q: q in pa and q in pb and pa[q][0] == pb[q][0] for q in pole}, {q: q in ma and q in mb and norm(ma[q], "dir") == norm(mb[q], "dir") for q in st}


if __name__ == "__main__":      # ladění: shoda.py <složka A> <složka B>…
    A = Path(sys.argv[1])
    for b in map(Path, sys.argv[2:]):
        fs = sorted({x.stem for x in A.glob("*.json")} & {x.stem for x in b.glob("*.json")}); a, c = nacti(A, fs), nacti(b, fs); p, m = porovnej(a, c)
        print(f"== {b.name}: {len(fs)} výřezů, výseč {sum(p.values())}/{len(p)}, směr {sum(m.values())}/{len(m)}")
        for q, ok in p.items():
            if not ok: print("  ", *q, "| A", a[0].get(q, ("", "-"))[1][:60], "| B", c[0].get(q, ("", "-"))[1][:60])
        for q, ok in m.items():
            if not ok: print("  ", *q, a[1].get(q, {}).get("dir"), c[1].get(q, {}).get("dir"))
