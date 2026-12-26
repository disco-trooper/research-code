"""Čtení data narození ze stránky BBLD."""
import re
from datumy import Datum, na_novy, platne

STARY = r"a\.?\s*S(?:t|til)?\b\.?|alten Stils|jul(?:\.|ian)"
NOVY = r"n\.?\s*S(?:t|til)?\b\.?|neuen Stils|greg(?:\.|or)"
ISO = r"(\d{4})-(\d{2})-(\d{2})"
LOMENE = re.compile(ISO + r"\s*/\s*(?:(?:(\d{4})-)?(\d{2})-)?(\d{2})(?![\d-])")  # staré/nové: 1854-05-22/06-03


def narozeni(html: str) -> dict:
    """{'text', 'stare', 'nove', 'druh'}; druh: dvojice / jen staré / jen nové / neoznačené / neúplné / víc dat."""
    m = re.search(r'<p class="dates">(.*?)</p>', html, re.S)
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.split(r"<br\s*/?>", m[1])[0])).strip() if m else ""
    text = re.sub(r"\[[^\]]*\]", " ", text)  # v hranatých závorkách jsou údaje jiných zdrojů
    ven = {"text": text, "datum": None, "stare": None, "nove": None, "druh": "neúplné"}
    if not text.startswith("*") or "~" in text:  # ~ značí křest
        return ven
    if d := LOMENE.search(text):
        r, m, n, r2, m2, n2 = (int(x) if x else None for x in d.groups())
        stare, nove = (r, m, n), (r2 or r, m2 or m, n2)
        if platne(stare) and platne(nove):
            ven |= {"stare": stare, "nove": nove, "druh": "dvojice"}
        return ven
    nalezy = []
    for d in re.finditer(ISO, text):
        datum: Datum = (int(d[1]), int(d[2]), int(d[3]))
        if not platne(datum):
            return ven
        za, pred = text[d.end():].lstrip(" (["), text[:d.start()].rstrip()
        styl = next((s for s, v in (("stare", STARY), ("nove", NOVY))
                     if re.match(rf"(?:{v})(?!\.?\s*\d{{4}}-)", za, re.I) or re.search(rf"(?:{v})$", pred, re.I)), None)
        nalezy.append((datum, styl))
    styly = {s: d for d, s in nalezy if s}
    if len(nalezy) == 1 and not styly:
        ven |= {"druh": "neoznačené", "datum": nalezy[0][0]}
    elif len(nalezy) == 1:
        ven |= styly
        ven["druh"] = "jen staré" if "stare" in styly else "jen nové"
    elif len(nalezy) == 2 and styly:
        (a, sa), (b, sb) = nalezy
        stare = a if sa == "stare" or sb == "nove" else b
        ven |= {"stare": stare, "nove": b if stare is a else a, "druh": "dvojice"}
    elif len(nalezy) == 2 and na_novy(min(nalezy)[0]) == max(nalezy)[0]:
        ven |= {"stare": min(nalezy)[0], "nove": max(nalezy)[0], "druh": "dvojice"}
    elif nalezy:
        ven["druh"] = "víc dat"
    return ven
