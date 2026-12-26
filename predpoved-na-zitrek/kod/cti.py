"""Přečte výřezy složky třemi způsoby (Vision na očištěném, Vision na barevném, Tesseract) a uloží stupně osmi oblastí."""
import sys, json, pathlib, datetime as dt, re
from pravidla import radky, radky_tes, zaznamy, stupen, OBL
SLOVNIK = set((pathlib.Path(__file__).parent / "slovnik.txt").read_text().split()) if (pathlib.Path(__file__).parent / "slovnik.txt").exists() else set()
def cizi(t):
    """podíl slov předpovědi (bez části o větru), která nejsou ve slovníku z vývojových listů"""
    w = re.findall(r"[a-z]{2,}", re.sub(r"\b(?:gentle|light|moderate|fresh|brisk|variable|strong|high|diminishing|north|south|east|west)\w*[^;.]*winds?.*", "", t.lower()))
    return sum(x not in SLOVNIK for x in w) / max(1, len(w))
def sporne(v, o):
    """důvody, proč pole čte člověk nebo model očima; prázdný seznam = pole platí ze stroje"""
    a, b = v["cista"][o], v["barva"][o]; d = []
    if a[0] is None or b[0] is None: d.append("nenalezeno")
    elif a[0] != b[0]: d.append("rozdíl")
    if 9 in (a[0], b[0]): d.append("bez zítřka")
    if a[0] is not None:
        d += [p for p in a[1] if p in ("část", "bez času")]
        if "DNES" not in a[2]: d.append("bez noci")
        if cizi(a[3]) > .08: d.append("zkomolené")
    return d
def den(stem): return dt.date(int(stem[:4]), int(stem[4:6]), int(stem[6:8]))
def list_(d, stem, pri):
    z = {}
    for s in "ab":
        f = d / f"{stem}-{s}{pri}"
        if not f.exists(): continue
        for k, v in zaznamy(radky_tes(f) if "tes" in pri else radky(f, s == "a")).items(): z.setdefault(k, v)
    zi = (den(stem).weekday() + 1) % 7
    return {o: (*stupen(o, z.get(o), zi), z.get(o)) for o in OBL.values()}
if __name__ == "__main__":
    d = pathlib.Path(sys.argv[1]); out = {}
    for f in sorted(d.glob("*-a.jpg")):
        st = f.stem[:-2]; out[st] = {n: list_(d, st, p) for n, p in (("cista", ".vis.txt"), ("barva", ".barva.txt"), ("tes", ".tes.txt")) if n != "tes" or (d / f"{st}-a.tes.txt").exists()}
        for o in OBL.values(): out[st].setdefault("sporne", {})[o] = sporne(out[st], o)
    json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
    for st, v in out.items(): print(st, *(f"{n}:" + "".join("-" if v[n][o][0] is None else str(v[n][o][0]) for o in OBL.values()) for n in v if n != "sporne"), "sporných", sum(bool(x) for x in v["sporne"].values()))
