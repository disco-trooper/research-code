"""Měla obec v roce 2025 vyhlášku? Čte Sbírku právních předpisů podle datové schránky obce.

nice -n 15 uv run --no-project poplatky-obci/kod/sbirka.py
Sbírka nemá robots.txt (404) ani zveřejněný zákaz; jeden proud, pauza 1,5 s.
"""
import html
import json
import re
import time
import urllib.request
from collections import Counter
from datetime import date
from pathlib import Path

D = Path(__file__).parent.parent / "data"
S = D / "sbirka"
S.mkdir(exist_ok=True)
WEB = "https://sbirkapp.gov.cz"
DEN = date(2025, 1, 1)
KONEC = date(2025, 12, 31)


def stahni(cesta, jmeno):
    f = S / jmeno
    if not f.exists():
        r = urllib.request.Request(WEB + cesta, headers={"User-Agent": "vyzkum-poplatky/1.0 (jednorazova studie verejnych dat)"})
        f.write_bytes(urllib.request.urlopen(r, timeout=60).read())
        time.sleep(1.5)
    return f.read_text("utf8")


def text(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


def datum(s):
    m = re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", s or "")
    return date(int(m[3]), int(m[2]), int(m[1])) if m else None


def predpisy(ds):
    """Všechny řádky obce včetně zrušených a vymazaných."""
    radky, strana = [], 1
    while True:
        h = stahni(f"/vydavatel/{ds}?hlavni_typ=pp&page={strana}", f"{ds}-{strana}.html")
        pocet = int(re.search(r"Počet podání:\s*(\d+)", text(h))[1])
        nove = re.findall(r'<tr class="gov-journal__link">(.*?)</tr>', h, re.S)
        for r in nove:
            b = {k: text(v) for k, v in re.findall(r'data-title="([^"]+)"\s*>(.*?)</td>', r, re.S)}
            odkaz = re.search(r'href="/detail/(\w+)"', r)
            radky.append({
                "id": odkaz and odkaz[1], "cislo": b["Číslo právního předpisu"], "druh": b["Druh právního předpisu"],
                "nazev": b["Název právního předpisu"], "vyhlaseno": datum(b["Datum vyhlášení"]),
                "ucinnost": datum(b["Datum nabytí účinnosti"]), "stav": b["Platnost"], "zruseno": datum(b["Platnost"]),
            })
        if len(radky) >= pocet or not nove:
            assert len(radky) == pocet, (ds, len(radky), pocet)
            return radky
        strana += 1


def detail(r):
    t = text(stahni(f"/detail/{r['id']}", f"{r['id']}.html"))
    o = re.search(r"Oblast právní úpravy (.*?) (?:Datum nabytí|Datum vydání)", t)
    r["oblast"] = o[1] if o else ""
    r["vydano"] = datum((re.search(r"Datum vydání ([\d.]+)", t) or [None, ""])[1])


OBLAST = {"psi": ("místní poplatek ze psů",),
          "odpad": ("místní poplatek za obecní systém odpadového hospodářství", "místní poplatek za odkládání komunálního odpadu z nemovité věci")}

JINE = r"koeficient|kl[ií]d|požární|školsk|polici|technoparty|hlučn|pohyb psů|podomní|ovzduší|alkohol|pořádku"


def zarad(radky, t):
    """Vrátí (kód, předpisy k ručnímu čtení)."""
    kody, cist = set(), []
    for r in radky:
        if not r["id"]:
            continue
        n = r["nazev"].lower()
        if re.search(JINE, n) and not re.search(r"poplat|zruš|mění", n):
            continue  # název jasně patří jinam; nejasné názvy se otevřou
        detail(r)
        k_veci = any(o in r["oblast"] for o in OBLAST[t])
        obecna = bool(re.search(r"místních poplatcích", n)) and not k_veci
        if not (k_veci or obecna):
            continue
        cist.append(r)
        if re.search(r"kterou se (mění|ruší|zrušuj)|o zrušení|změna", n):
            continue
        konec = r["zruseno"] or date.max
        if r["ucinnost"] is None or r["ucinnost"] > KONEC or konec <= DEN:
            continue
        stara = r["vydano"] and r["vydano"] < date(2022, 1, 1)
        if stara and r["vyhlaseno"] > date(2024, 12, 31):
            kody.add("vlozena pozde")
        elif r["ucinnost"] > DEN:
            kody.add("ucinna az behem 2025")
        else:
            kody.add("obecna, precist" if obecna else "mela")
    for k in ("mela", "obecna, precist", "vlozena pozde", "ucinna az behem 2025"):
        if k in kody:
            return k, cist
    vymaz = any(r["druh"] == "VÝMAZ" and re.search(r"/20(2[2-5])", r["cislo"]) for r in radky)
    return ("chybi, ale je tu vymaz" if vymaz else "chybi"), cist


if __name__ == "__main__":
    vyber = json.load(open(D / "vyber.json"))
    for o in vyber:
        radky = predpisy(o["ds"])
        o["sbirka"], cist = zarad(radky, o["poplatek"])
        o["predpisu"] = len(radky)
        o["cist"] = [{k: str(v) if isinstance(v, date) else v for k, v in r.items()} for r in cist]
    json.dump(vyber, open(D / "sbirka.json", "w"), ensure_ascii=False, indent=1)
    for s in ("kandidat", "ma"):
        print(s, dict(Counter(o["sbirka"] for o in vyber if o["skupina"] == s)))
