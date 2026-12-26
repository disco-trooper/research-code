"""Přepočet kalendářů a čtení dat narození z BBLD, EEVA a GND. Datum je trojice (rok, měsíc, den)."""
import re
import xml.etree.ElementTree as ET

Datum = tuple[int, int, int]


def _jdn(d: Datum, julian: bool) -> int:
    r, m, n = d
    a = (14 - m) // 12
    y, k = r + 4800 - a, m + 12 * a - 3
    zaklad = n + (153 * k + 2) // 5 + 365 * y + y // 4
    return zaklad - 32083 if julian else zaklad - y // 100 + y // 400 - 32045


def _greg(j: int) -> Datum:
    f = j + 1401 + (4 * j + 274277) // 146097 * 3 // 4 - 38
    e = 4 * f + 3
    h = 5 * (e % 1461 // 4) + 2
    m = (h // 153 + 2) % 12 + 1
    return e // 1461 - 4716 + (14 - m) // 12, m, h % 153 // 5 + 1


def na_novy(stare: Datum) -> Datum:
    return _greg(_jdn(stare, True))


def posun(stare: Datum) -> int:
    """Správný posun ve dnech pro datum starého kalendáře."""
    return _jdn(stare, True) - _jdn(stare, False)


def rozdil(a: Datum, b: Datum) -> int:
    """a − b ve dnech, obě data čtená jako gregoriánská."""
    return _jdn(a, False) - _jdn(b, False)


def platne(d: Datum) -> bool:
    r, m, n = d
    return 1 <= m <= 12 and 1 <= n <= (31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)[m - 1]


# ---------- GND ----------
MARC = "{http://www.loc.gov/MARC21/slim}"
NAROZENI = re.compile(r"^(\d{2})\.(\d{2})\.(\d{4})\s*(?:-|$)")
PRIZNANI = re.compile(
    r"julian(?:isch|\.)|gregor(?:ianisch|\.)|jul\.|greg\.|kalender|calendar|st\.\s*st|\b[anv]\.\s*s(?:t\b|t\.|\.)|"
    r"\b(?:alte[nrs]?|neue[nrs]?)\s+stil|\bstils?\b|\bo\.\s*s\.|старо|стиль|нов\. ст", re.I)
MESIC = r"(?:jan|feb|mär|maer|apr|mai|jun|jul|aug|sep|okt|nov|dez)[a-zä]*\.?"
CELE_DATUM = re.compile(
    rf"\b(\d{{1,2}})\s*[./]\s*(?:\(\s*\d+\.?\s*\)\s*)?(?:(\d{{1,2}})\s*[./]|({MESIC}))\s*(1[789]\d\d)\b", re.I)
JINE_NAROZENI = re.compile(r"geburts?(?:tag|dat)[^;|]*?\b(\d{1,2})\.\s*(\d{1,2})\.", re.I)
WEB = re.compile(r"https?://\S+")
DVOJDATUM = re.compile(
    r"\b\d{1,2}\.?(?:\d{1,2}\.)?\s*(?:\(\s*\d{1,2}\.?(?:\s*\d{1,2}\.)?\s*\)|\[\s*\d{1,2}\.?\s*\]|/\s*\d{1,2}\.)\s*\.?\s*"
    rf"(?:\d{{1,2}}\.|{MESIC})", re.I)
CISLA_MESICU = {m: i for i, m in enumerate("jan feb mär apr mai jun jul aug sep okt nov dez".split(), 1)}


def gnd_zaznamy(xml: str) -> list[dict]:
    """Data narození a volné poznámky z každého platného záznamu MARC."""
    ven = []
    for rec in ET.fromstring(xml).iter(MARC + "record"):
        if (rec.findtext(MARC + "leader") or " " * 6)[5] in "dx":
            continue  # zrušený nebo sloučený záznam
        data, pozn, zdroje, cisla = [], [], [], set()
        for f in rec.iter(MARC + "datafield"):
            pod = [(s.get("code"), s.text or "") for s in f.iter(MARC + "subfield")]
            tag = f.get("tag")
            if tag == "035":
                cisla |= {v.removeprefix("(DE-588)") for c, v in pod if v.startswith("(DE-588)")}
            elif tag == "548":
                kody = {v for c, v in pod if c == "4"}
                if "datx" in kody:
                    data += [(int(m[3]), int(m[2]), int(m[1]))
                             for c, v in pod if c == "a" and (m := NAROZENI.match(v))]
                if kody & {"datx", "datl"}:
                    pozn += [v[2:] for c, v in pod if c == "9" and v.startswith("v:")]
            elif tag == "670":
                zdroje.append(" ".join(v for c, v in pod if c in "abu"))
            elif tag in ("667", "675", "678", "680"):
                pozn.append(" ".join(v for c, v in pod if c in "abi"))
        ven.append({"data": sorted(set(data)), "poznamky": pozn, "zdroje": zdroje, "cisla": cisla})
    return ven


def skupina(z: dict) -> str:
    """obě data / přiznané / tiché / bez data (PLAN.md, Výběr 4)."""
    if not z["data"]:
        return "bez data"
    if len(z["data"]) > 1:
        return "obě data"
    rok = z["data"][0][0]
    for t in z["poznamky"] + z["zdroje"]:
        t = WEB.sub(" ", t)
        if PRIZNANI.search(t) or DVOJDATUM.search(t):
            return "přiznané"
    for t in z["poznamky"]:
        if any((int(m[2]), int(m[1])) != z["data"][0][1:] for m in JINE_NAROZENI.finditer(t)):
            return "přiznané"
        for m in CELE_DATUM.finditer(t):
            mes = int(m[2]) if m[2] else CISLA_MESICU.get(m[3][:3].lower().replace("mae", "mär"), 0)
            d = (int(m[4]), mes, int(m[1]))
            if abs(d[0] - rok) <= 1 and d != z["data"][0]:
                return "přiznané"
    return "tiché"


# ---------- EEVA ----------
def eeva_dvojice(html: str) -> tuple[Datum, Datum] | None:
    """(nové, staré); stránka je v pořadí měsíc/den/rok."""
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
    m = re.search(r"Geburtsdatum \(n\.St\./a\.St\.\): (\d+)/(\d+)/(\d{4}) / (\d+)/(\d+)/(\d{4})", t)
    if not m:
        return None
    a = [int(x) for x in m.groups()]
    return (a[2], a[0], a[1]), (a[5], a[3], a[4])
