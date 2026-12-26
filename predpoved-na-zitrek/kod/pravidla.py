"""Z rozpoznaného textu listu najde osm oblastí a zařadí předpověď deště na zítřek podle PRAVIDLA-CTENI.md.
Stupně: 0 ne, 1 možná nebo nejasná část, 2 ano, 9 pro zítřek nic není, None nenalezeno."""
import re, datetime as dt
from rapidfuzz import fuzz, process

DNY = "monday tuesday wednesday thursday friday saturday sunday".split()
OBL = {"district of columbia": "WAS", "maryland": "MD", "new jersey": "NJ", "eastern pennsylvania": "EPA",
       "eastern new york": "ENY", "western new york": "WNY", "virginia": "VA", "ohio": "OH"}
STATY = """maine|new hampshire|vermont|massachusetts|rhode island|connecticut|new england|northern new england|southern new england|
delaware|west virginia|western pennsylvania|north carolina|south carolina|georgia|florida|eastern florida|western florida|northern florida|
southern florida|extreme northwest florida|alabama|mississippi|louisiana|texas|eastern texas|western texas|new mexico|oklahoma|indian territory|arkansas|tennessee|
kentucky|indiana|illinois|lower michigan|upper michigan|michigan|wisconsin|minnesota|iowa|missouri|north dakota|south dakota|nebraska|kansas|
colorado|wyoming|montana|utah|arizona|nevada|idaho|northern idaho|southern idaho|california|northern california|southern california|washington|oregon|eastern washington|western washington|eastern oregon|western oregon|
the upper lakes|the lower lakes|lake erie|lakes erie and ontario|lake ontario|lake michigan|lake superior|lake huron|lake pepin""".replace("\n", "").split("|") + list(OBL)
KONEC = re.compile(r"general\s+fore|marine\s+fore|weather\s+cond|weather\s+oond|forecast\s+dis|forecaster|forecast\s+of|state\s+forecasts|^price|^weather\s+forecasts\s+by|^signals|warnings\s+(are|have)|^forecasts?\s+(till|until)|river.stages|heavy\s+red\s+dot|shaded\s+areas|the\s+symbol|^note\b|tropic\w+\s+dist", re.I)

def norm(s):
    s = s.replace("—", "-").replace("–", "-").replace("’", "'").replace("•", " ").replace("|", " ")
    return re.sub(r"\s+", " ", s).strip()

def radky(cesta, levy):
    """řádky Vision (y, x0, x1, výška, text) slepené podle výšky na listu; vyhodí útržky sousedního sloupce"""
    r = []
    for l in open(cesta, encoding="utf8"):
        p = l.rstrip("\n").split("\t")
        if len(p) < 5: continue
        y, x0, x1, h = map(float, p[:4])
        if levy and x0 > .90: continue
        if not levy and (x1 < .10 or x0 > .80): continue
        r.append((y, x0, x1, h, p[4]))
    r.sort(); out = []
    for y, x0, x1, h, t in r:
        if out and abs(out[-1][0] - y) < .006 and (x0 >= out[-1][2] - .02 or x1 <= out[-1][1] + .02):
            o = out[-1]
            out[-1] = (o[0], min(o[1], x0), max(o[2], x1), h, (o[4] + " " + t) if x0 > o[1] else (t + " " + o[4]))
        else: out.append((y, x0, x1, h, t))
    return dva_sloupce(out, r) if levy else out

def dva_sloupce(out, r):
    """v letech kolem 1909 je rámeček rozdělen na dva úzké sloupce: levý se čte celý před pravým"""
    zac = next((y for y, _, _, _, t in r if re.search(r"FORE\w+ +(T\w+L|UNTIL)", t)), None)
    if zac is None: return out
    p = [l for l in r if l[0] > zac + .01]
    prav = [l for l in p if l[1] > .44]; lev = [l for l in p if l[2] < .56]
    if len(prav) < 8 or len(lev) < 8 or len(prav) + len(lev) < .8 * len(p): return out
    return [l for l in out if l[0] <= zac + .01] + sorted(l for l in p if l[1] <= .44) + sorted(prav)

def radky_tes(cesta):
    return [(i / 200, 0, 1, 0, re.sub(r"^[^A-Za-z]*(?:\w{1,2}[^\w]+){0,3}(?=[A-Z][a-z])", "", l)) for i, l in enumerate(open(cesta, encoding="utf8").read().splitlines()) if l.strip()]

def hlavicka(t, styl_for=False):
    """seznam oblastí na začátku odstavce; vrátí (oblasti, zbytek) nebo None. styl_for: list píše „For Ohio, …“"""
    t = re.sub(r"^[^A-Za-z]*", "", t)
    m = re.match(r"(?:[A-Za-z]{0,4}[ro]r|[A-Z]{1,2}[a-z]?r|Fo|or|[VYKN]or)[ ,.-]+(?=(?:the |The |[A-Za-z]))", t)
    zb, ob, prvni = (t[m.end():] if m else t), [], True
    while True:
        z = re.sub(r"^(?:[\s,.;:]|and\b|ano\b|aud\b|the\b(?! upper| lower))+", "", zb, flags=re.I)
        nej = None
        sl = z.split(" ")
        for k in range(1, min(5, len(sl)) + 1):
            kus = re.sub(r"[^a-z ]", "", re.sub(r"-\s*", "", " ".join(sl[:k]).lower())).strip()
            if len(kus) < 4: continue
            kus = re.sub(r"^(?:[efrk][an]\w{0,2}t?ern|enstern)\b", "eastern", kus); kus = re.sub(r"^\w{0,2}(?<![ae])estern\b", "western", kus); kus = re.sub(r"^wee?t\b", "west", kus)
            x = process.extractOne(kus, STATY, scorer=fuzz.ratio)
            if x and x[1] >= (74 if m and len(kus) > 5 else 79 if len(kus) > 8 else 84 if len(kus) > 5 else 88) and (nej is None or x[1] >= nej[1] - 3): nej = (x[0], x[1], k)
            if re.search(r"[,;.]$", sl[k-1]): break
        if not nej: break
        ob.append(nej[0]); zb = " ".join(sl[nej[2]:]); konec = sl[nej[2]-1]
        if not re.search(r"[,.;:]$", konec) and not re.match(r"\s*(and|ano|aud)\b", zb): break
    if not ob or (styl_for and not m) or re.match(r"\s*(valley|river|states)", zb): return None
    if ob[0] == "virginia" and "western pennsylvania" in ob: ob[0] = "west virginia"      # ztracené „West“
    if not m and not re.match(r"[A-Z]", t): return None
    return ob, zb

def zaznamy(rr, misto=None):
    """{oblast: text předpovědi} z řádků jednoho sloupce; do misto uloží (y0, y1, x0, x1) odstavce pro výřez k ručnímu čtení"""
    out, akt, buf, kde = {}, None, [], []
    sf = sum(bool(re.match(r"\W*(For|Por|Yor|Kor|Fer|ror|Nor)[ -]", r[4])) for r in rr) >= 3
    def uloz():
        if akt:
            s = norm(" ".join(buf)); s = re.sub(r"\s[A-Z][.,] ?[A-Z][.,] [A-Z]{4,}.*$|\s1\S{2}[°*].*$", "", s); s = re.sub(r"(\w)-\s+(\w)", r"\1\2", s)
            for a in akt:
                if a in OBL and OBL[a] not in out:
                    out[OBL[a]] = s
                    if misto is not None and kde:
                        misto[OBL[a]] = (min(r[0] - r[3] for r in kde), max(r[0] + r[3] for r in kde), min(r[1] for r in kde), max(r[2] for r in kde))
    i = 0
    while i < len(rr):
        t = norm(rr[i][4])
        if KONEC.search(t) and not re.match(r"For .*(fair|rain|snow|shower)", t):
            uloz(); akt, buf = None, []; i += 1; continue
        spoj = t
        h = hlavicka(t, sf); j = i
        # seznam oblastí pokračuje na dalším řádku
        while h and not re.search(r"[a-z]{3}", h[1]) and j + 1 < len(rr) and j < i + 3:
            j += 1; spoj = re.sub(r"-$", "", spoj) + ("" if spoj.endswith("-") else " ") + norm(rr[j][4]); h = hlavicka(spoj, sf)
        if h and not re.match(r"\s*(winds|portion|coast|and north|is|are|was|to Hatteras)", h[1]):
            uloz(); akt, buf, kde = h[0], [h[1]], list(rr[i:j+1]); i = j + 1; continue
        if akt: buf.append(t); kde.append(rr[i])
        i += 1
    uloz(); return out

DEST = r"(?:rains?|raln|snows?|anow|shower(?:s|y)?|thunder\w*|sleet|drizzle|flurries|furries|precipitation|squalls?|hail)"
MOZNA = r"(?:probabl\w*|possib\w*|likel\w*|threat\w*|unsettled|clearing|ending|chance)"
SMER = r"(?:north|south|east|west|central|interior|coast|mountain|lake|northern|southern|eastern|western)"
# vztah pojmenované části státu k městu: A město v ní leží, N neleží, jinak ? (nejasné)
CASTI = {
 "WAS": (r".", r"$^"),
 "MD": (r"central|north(?!west)|northern|northeast|north-?central|east(?!ern shore)|eastern", r"west|south|mountain"),
 "NJ": (r"south(?!west)|southern|southeast|coast|east(?!ern pa)|eastern", r"north|west|interior|central"),
 "EPA": (r"south(?!west)|southern|southeast|east|eastern", r"north|west|central|interior|mountain|lake"),
 "ENY": (r"south(?!west)|southern|southeast|coast|long island", r"north|west|central|interior|mountain|lake"),
 "WNY": (r"west|western|lake|northwest|southwest", r"east|central|interior|southeast|northeast"),
 "VA": (r"west(?!ern shore)|western|central|interior", r"north|south|east|coast|extreme west"),
 "OH": (r"north(?!west)|northern|northeast|lake", r"south|west|central")}

def cast(obl, kus):
    """kus = 'in west and north portions' apod.; vrátí 2 město uvnitř, 1 nejasné, 0 mimo, None bez části"""
    m = re.search(r"\b(?:in|on|along|near|over|except)\b[^;.]*?\b(extreme )?" + SMER, kus)
    if not m: return None
    cs = re.findall(r"(?:extreme )?(?:north-?central|south-?central|east-?central|west-?central|northeast\w*|northwest\w*|southeast\w*|southwest\w*|north\w*|south\w*|east\w*|west\w*|central|interior|coast|mountain\w*|lakes?|long island)", kus[m.start():])
    ano, ne = CASTI[obl]; v = []
    for c in cs:
        ex = c.startswith("extreme "); z = c.replace("extreme ", "")
        z = re.sub(r"ern$", "", z)
        if ex and obl in ("MD", "VA"): v.append(0); continue
        if re.fullmatch(r"northeast|northwest|southeast|southwest", z):
            tab = {"MD": {"northeast": 2, "northwest": 0, "southeast": 0, "southwest": 0}, "NJ": {"southeast": 2, "northeast": 0, "northwest": 0, "southwest": 0},
                   "EPA": {"southeast": 2, "northeast": 0, "northwest": 0, "southwest": 0}, "ENY": {"southeast": 2, "northeast": 0, "northwest": 0, "southwest": 0},
                   "WNY": {"northwest": 2, "southwest": 2, "northeast": 0, "southeast": 0}, "VA": {"southwest": 1, "northwest": 0, "northeast": 0, "southeast": 0},
                   "OH": {"northeast": 2, "northwest": 0, "southeast": 0, "southwest": 0}, "WAS": {}}
            v.append(tab[obl].get(z, 1)); continue
        t2 = {"MD": {"central": 2, "north": 2, "north-central": 2, "northcentral": 2, "east": 2, "west": 0, "south": 0, "mountain": 0, "west-central": 0},
              "NJ": {"south": 2, "coast": 2, "east": 2, "north": 0, "west": 0, "interior": 0, "central": 0},
              "EPA": {"south": 2, "east": 2, "north": 0, "west": 0, "central": 0, "interior": 0, "mountain": 0, "lake": 0, "south-central": 0, "north-central": 0},
              "ENY": {"south": 2, "coast": 2, "long island": 2, "north": 0, "west": 0, "central": 0, "interior": 0, "mountain": 0, "west-central": 0, "north-central": 0},
              "WNY": {"west": 2, "lake": 2, "lakes": 2, "east": 0, "central": 0, "interior": 0},
              "VA": {"west": 2, "central": 2, "interior": 2, "west-central": 2, "south-central": 2, "north": 0, "south": 1, "east": 0, "coast": 0, "mountain": 1},
              "OH": {"north": 2, "lake": 2, "lakes": 2, "south": 0, "west": 0, "central": 0, "north-central": 1, "east": 1}, "WAS": {}}
        v.append(t2[obl].get(re.sub(r"mountain\w*", "mountain", z), 1))
    return max(v) if v else 1

def uprav(s, zitra):
    """sjednotí časová slova: DNES noc, ZITRA, ZNOC (zítra v noci), POZITRI"""
    s = " " + norm(s).lower() + " "
    s = re.sub(r"\b(?:to|lo|ti|co|t0|tc)[ -.]{0,2}[nm][il1]g[bhl]?[ht]+t?\w{0,1}\b|\btonight\b|\bto-?ni\w{0,4}ht\b", " DNES ", s)
    s = re.sub(r"this\s+aft\w+", " ODPO ", s)
    d = {x: i for i, x in enumerate(DNY)}; out = []
    for w in s.split():
        k = re.sub(r"[^a-z]", "", w); c = re.search(r"[;.,:]+$", w); c = c.group() if c else ""
        nej = process.extractOne(k, DNY, scorer=fuzz.ratio) if len(k) >= 5 else None
        if nej and nej[1] >= 72 and k.endswith(("ay", "av", "dy", "a", "y")):
            r = (d[nej[0]] - zitra) % 7
            out.append({0: "ZITRA", 1: "POZITRI"}.get(r, "JINYDEN") + c)
        else: out.append(w)
    s = " ".join(out)
    s = re.sub(r"ZITRA\s+(?=night)", "ZITRA_", s).replace("ZITRA_night", "ZNOC")
    s = re.sub(r"(afternoon|evening|late)\s+or\s+(at\s+night|night|ZNOC|ZITRA night)", r"\1", s)
    s = re.sub(r"\bat night\b", "ZNOC", s)
    s = re.sub(r"\bby (?:ZNOC|night)\b", "possibly ZITRA", s)          # „showers by Thursday night“: může začít už ve dne
    s = re.sub(r"\bi(?= (?:extreme |north|south|east|west|cast))", "in", s); s = re.sub(r"\bcast(?=ern\b| portion)", "east", s)
    s = re.sub(r"\band\s*[;,.:]\s*(?=ZITRA)", "and ", s)
    return re.sub(r"\s+", " ", s).strip()

CAS = r"(?:ODPO|DNES|ZITRA|ZNOC|POZITRI|JINYDEN)"

def useky(s):
    """rozdělí text na dvojice (časy, text, spojka); počasí před časem patří k němu, po posledním čase k poslednímu"""
    out, posl = [], None
    for v in re.split(r"[;.]\s*", s):
        if not v.strip(): continue
        cs = [m for m in re.finditer(rf"{CAS}(?:\s+(?:morning|afternoon|early|late))?(?:\s*,?\s*(?:and|or|and probably|and possibly|or possibly|and early|or early|and late|and in the|or on|and on)\s+(?:probably |possibly |early |late )?{CAS}(?:\s+(?:morning|afternoon))?)*", v)]
        if not cs: out.append((posl, v, "")); continue
        for i, m in enumerate(cs):
            pred = v[(cs[i-1].end() if i else 0):m.start()].strip(" ,")
            po = v[m.end():(cs[i+1].start() if i + 1 < len(cs) else len(v))].strip(" ,")
            cas = m.group()
            if i == 0 and not pred:                       # „ZITRA fair, …“: text po čase patří k němu
                if i + 1 < len(cs):                       # „ZITRA cloudy, followed by showers ZNOC“: poslední část patří k dalšímu času
                    ks = re.split(r",\s*|\s+(?=followed\b|with\b)", po); zb = ks.pop() if len(ks) > 1 else ""
                    if zb: po = ", ".join(ks)
                out.append((cas, po, cas))
                if i + 1 < len(cs) and zb: out.append((cs[i+1].group(), zb, cs[i+1].group()))
            else:
                ks = [k for k in re.split(r",\s*", pred) if k.strip()]
                if i and len(ks) > 1:                     # „fair to-night and ZITRA, except snow along the lake, colder DNES“: před poslední čárkou patří k předchozímu času
                    out.append((cs[i-1].group(), ", ".join(ks[:-1]), "")); pred = ks[-1]
                if i + 1 == len(cs) and re.match(r"(?:in|on|along|near|over)\b", po) and not re.search(DEST, po.split(",")[0]): pred, po = pred + " " + po, ""      # „showers ZITRA in west portion“
                out.append((cas, pred, cas))
                if i + 1 == len(cs) and po: out.append((cas, po, cas))
            posl = cas
    return out

def stupen(obl, text, zitra):
    """(stupeň, příznaky, upravený text)"""
    if text is None: return None, ["chybí"], ""
    s = uprav(text, zitra); pr = set()
    bez = re.sub(r"\b\w+ (?:to \w+ )?(?:\w+ )?(?:winds?|gales?)\b[^;.]*", " ", s)
    if not re.search(CAS, s):
        us = [("ZITRA", bez, "")]; pr.add("bez času")
    else: us = useky(s)
    if not any("ZITRA" in (c or "ZITRA") or "ZNOC" in (c or "") for c, _, _ in us): return 9, ["bez zítřka"], s
    g, minule = 0, ""
    for cas, t, spoj in us:
        # „showers to-night and in west portion ZITRA“: srážky se opakují z předchozí části věty
        if re.match(r"and (?:probably |possibly )?(?:in|on|along|over|near)\b", t) and not re.search(DEST, t) and re.search(rf"\b{DEST}\b", minule.split(",")[-1]):
            t = re.sub(r"^and (probably |possibly )?", r"\1showers ", t)
        minule = t
        if cas is None: cas = "DNES a ZITRA"
        if "ZITRA" not in cas: continue
        vyh = bool(re.search(r"\bor\b|probably|possibly", spoj) and re.search(r"(?:\bor|probably|possibly)\s+(?:probably |possibly |early )?ZITRA|ZITRA\s*,?\s*or", spoj))
        casti = re.split(r",\s*|\s+(?=except\b|followed\b|preceded\b|with\b|but\b)", t); 
        for i, k in enumerate(casti):
            if i and re.search(r"(?:probably|possibly)$", casti[i-1].strip()): k = "probably " + k
            if re.search(r"\bpreceded\b", k): continue
            if re.search(r"\bZNOC\b", k): continue
            r = re.search(rf"\b{DEST}\b", k); m = re.search(MOZNA, k)
            if not r and not m: continue
            if m and not r and m.group().startswith(("probabl", "possib", "likel", "chance")): 
                if re.search(r"clear|ending", k): g = max(g, 1); pr.add("clearing")
                continue
            c = cast(obl, k[(r or m).start():])
            if c is not None or re.search(r"portion|coast|interior|lake|mountain|ern\b", k): pr.add("část")
            if m and m.group().startswith("clear"): pr.add("clearing")
            nejiste = m and (not r or m.start() < r.start() or re.search(rf"{DEST}\s+(?:is |are )?(?:probable|likely|possible|clearing|ending)", k))
            h = 1 if (nejiste or vyh) else 2
            if c is not None: h = 0 if c == 0 else min(h, c)
            g = max(g, h)
    return g, sorted(pr), s
