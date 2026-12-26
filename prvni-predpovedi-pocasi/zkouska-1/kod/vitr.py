"""Převod textu předpovědi na výseč podle PRAVIDLA-TEXTU.md a pomocné funkce. Úhly ve stupních, S = 0, V = 90."""
import re

B16 = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
UHEL = {b: i * 22.5 for i, b in enumerate(B16)}
KRAJE = {
    "sever": ["thurso", "wick", "nairn", "aberdeen", "leith", "ardrossan", "greenock", "berwick"],
    "irsko": ["portrush", "greencastle", "galway", "valentia", "queenstown", "capeclear", "rochespoint"],
    "stred": ["liverpool", "holyhead", "pembroke", "bristol"],
    "vychod": ["shields", "scarborough", "hull", "yarmouth"],
    "jihozapad": ["penzance", "plymouth", "weymouth", "portland"],
    "jihovychod": ["portsmouth", "dover", "london"]}
KRAJE["jih"] = KRAJE["jihozapad"] + KRAJE["jihovychod"]
KRAJE["zapad"] = KRAJE["irsko"] + KRAJE["stred"]


def kraj(t):
    """Název kraje z listu -> klíč; None pro pevninu a neznámé."""
    s = re.sub(r"[^a-z]", "", t.lower().replace("&", "and"))
    if "france" in s: return None
    for k, v in (("northbritain", "sever"), ("scotland", "sever"), ("northern", "sever"), ("ireland", "irsko"), ("central", "stred"),
                 ("swengland", "jihozapad"), ("seengland", "jihovychod"), ("southengland", "jih"), ("southern", "jih"),
                 ("western", "zapad"), ("east", "vychod")):
        if k in s: return v
    return None


def bod(t):
    """Jeden směr měření ('N.N.W.', 'NW by W') -> stupně, jinak None."""
    s = re.sub(r"[.\s]", "", t.upper())
    if s.isdigit(): return int(s) * 11.25 % 360 if 1 <= int(s) <= 32 else None   # listy 1863: NNE = 2, E = 8 … N = 32
    m = re.fullmatch(r"([NESW]{1,3})(?:BY|B)([NESW])", s)
    if m and m[1] in UHEL:
        d = (UHEL[m[2]] - UHEL[m[1]] + 180) % 360 - 180
        return (UHEL[m[1]] + (11.25 if d > 0 else -11.25)) % 360
    return UHEL.get(s)


SLOVA = re.compile(r"""(?P<dop>in\s+(?:some\s+)?places|at\s+times|perhaps)|(?P<zpet>(?:&|and)\s*back)|(?P<veer>\bveering\b)|(?P<back>\bbacking\b)
 |(?P<zdroj>\bfrom\b)|(?P<smer>\b(?:(?:north|south|east|west)[\s-]*)+(?:erly|ern|ly|ward|wards)?\b(?:\s*by\s*(?:north|south|east|west)\b)?
 |(?<![A-Za-z])(?<![a-z]\.)[NSEW](?:\.?\s?[NSEW]){0,2}(?:\.?'?ly|\.?erly)?(?![A-Za-z])(?:\s*(?:by|b\.)\s*[NSEW](?![A-Za-z]))?)
 |(?P<nebo>\bor\b)|(?P<do>\bto\b|–|—|-)|(?P<a>\band\b|&|,)|(?P<by>\bby\b)|(?P<jine>[^\W\d_]+(?:\.e\b)?|\[\?\])""", re.I | re.X)


def smer_slova(t):
    s = t.lower()
    p = re.split(r"\bby\b|\bb\.", s)
    def z(x):
        x = re.sub(r"\b([nsew])\b", r"\1", x)
        if re.search("north|south|east|west", x):
            return "".join(w[0] for w in re.findall("north|south|east|west", x)).upper()
        return re.sub(r"[^NSEW]", "", re.sub(r"(erly|ly)", "", x).upper())
    a = z(p[0])
    # 'SEN' apod. není směr
    return bod(a + ("BY" + z(p[1]) if len(p) > 1 and z(p[1]) else ""))


def vysec(text, s_pridavkem=True, protilehle=+1):
    """Vrátí (střed, šířka) po rozšíření o 22,5° na obou koncích, nebo (None, důvod)."""
    if re.search(r"\byesterday\b", text, re.I): return None, "odkaz na včerejšek"
    text = re.sub(r"(?<=[NSEWnsew])[.\s]*,?\s*[-–—]\s*(?=[NSEW](?:[NSEW.\s]|$))", " to ", text)
    poz = lo = hi = None; spoj = None; dopl = False; smysl = 0; konec = False; dopln = []
    for m in SLOVA.finditer(text):
        d = m.lastgroup
        if d == "smer":
            u = smer_slova(m[0])
            if u is None: return None, "nečitelný směr"
            if konec and not dopl: return None, "bez pravidla: směr až za sílou"
            if dopl:
                if s_pridavkem: dopln.append(u)
                dopl = False; continue
            if poz is None: poz = lo = hi = u
            else:
                k = (u - poz) % 360
                if smysl: k = k if smysl > 0 else k - 360 if k else 0
                elif k == 180: k = 180 * protilehle
                elif k > 180: k -= 360
                poz += k; lo, hi = min(lo, poz), max(hi, poz)
            smysl = 0
        elif d == "veer": smysl = 1; konec = False
        elif d == "back": smysl = -1; konec = False
        elif d == "dop": dopl = True
        elif d == "jine":
            if m[0] == "[?]" and not konec: return None, "nečitelné slovo ve směru"
            if poz is not None: konec = True
    if poz is None:
        return None, "jen variable" if re.search("variable", text, re.I) else "směr chybí"
    for u in dopln:
        s = (lo + hi) / 2; k = (u - s + 180) % 360 - 180
        if abs(k) > (hi - lo) / 2: lo, hi = min(lo, s + k), max(hi, s + k)
    w = hi - lo + 45
    if w > 270: return None, "širší než 270°"
    return ((lo + hi) / 2 % 360, w), None


ODKAZ = re.compile(r"^\W*(?:as\s+(?:next\s+)?above|do\b\.?|ditto|[\"”“]+)", re.I)


def sloupec(texty, podobne=False):
    """Rozvine odkazy shora dolů. podobne=True bere i 'similar' jako odkaz (citlivost, v pravidlech chybí)."""
    out = []
    for t in texty:
        o = re.compile(ODKAZ.pattern + r"|^\W*similar(?:\s+to\s+next\s+above)?", re.I) if podobne else ODKAZ
        m = o.match(t)
        if m and out:
            zb = t[m.end():]
            t = out[-1] + " " + zb if vysec(zb)[0] is None else zb
        out.append(t)
    return out


def test():
    T = {"SW to NW & back": (270, 135), "SW": (225, 45), "S.W. to N.W., fresh": (270, 135), "N to S": (90, 225), "E. to S. and W. ; fresh to strong": (180, 225),
         "Southerly to Northwest - strong - rain": (247.5, 180), "NW to SW, in places to S": (247.5, 180), "SW by W": (236.25, 45), "SW or NW": (270, 135),
         "S backing to E": (135, 135), "NW veering to NE": (0, 135), "S—W, mod, rainy": (225, 135), "NNE to WNW - strong": (337.5, 135),
         "Easterly to S and SW": (157.5, 180), "SW,-NW, fresh": (270, 135), "WNW to NNE Strong to mod.e": (337.5, 135), "S.S.W. to N.W. & W.": (258.75, 157.5)}
    for t, o in T.items():
        v = vysec(t); assert v[0] == o, (t, v, o)
    assert vysec("Variable, light")[0] is None and vysec("S.E. fresh to a gale from S.W.")[0] is None and vysec("[?] to N and W")[0] is None
    assert vysec("N to S", protilehle=-1)[0] == (270, 225)
    assert sloupec(["SW to W, fresh", "As next above", "do. strong"])[1] == "SW to W, fresh " and bod("N.N.W.") == 337.5 and bod("8") == 90
    print("vitr.py: testy v pořádku")


if __name__ == "__main__": test()
