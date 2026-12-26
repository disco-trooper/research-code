"""Stáhne vybrané dny, hned při čtení nahradí VIN, technika a stanici náhodným číslem a surový soubor zahodí.

Klíč náhradních čísel existuje jen v paměti jednoho běhu, proto se vše načítá najednou.
Číslo auta platí jen v rámci dne; technik a stanice napříč dny.
"""
import gzip
import hmac
import io
import json
import re
import secrets
import time
import urllib.request
import xml.etree.ElementTree as ET
from multiprocessing import Pool
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
KLIC = None
EMISE = re.compile(r"^8\.2(\.|$)")  # závady emisí nepatří technické části


def nastav(klic):
    global KLIC
    KLIC = klic


def stahni(url):
    for pokus in range(4):
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                b = r.read()
            return gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b
        except OSError:
            time.sleep(10 * (pokus + 1))
    raise RuntimeError(url)


def kod(druh, text):
    if not text:
        return None
    return hmac.new(KLIC, f"{druh}|{text.strip()}".encode(), "sha256").hexdigest()[:16]


def prohlidky(xml, den):
    r = []
    for _, p in ET.iterparse(io.BytesIO(xml)):
        p.tag = p.tag.rsplit("}", 1)[-1]
        if p.tag != "Prohlidka":
            continue
        t = lambda cesta: (p.findtext(cesta) or "").strip() or None
        zav = [((z.findtext("Kod") or "").strip(), (z.findtext("Zavaznost") or "").strip())
               for z in p.findall("Vysledek/ZavadaSeznam/Zavada")]
        tech = [x for x in zav if not EMISE.match(x[0])]
        r.append({
            "den": den, "stanice": kod("s", t("Stanice/Cislo")), "auto": kod(den, t("Vozidlo/Vin")),
            "protokol": kod("p", t("EmisniCast/CisloProtokolu")),
            "ma_tech": p.find("TechnickaCast") is not None,
            "technik": kod("t", t("TechnickaCast/OdpovednaOsoba")),
            "od": t("TechnickaCast/CasoveUdaje/Zahajeni"), "do": t("TechnickaCast/CasoveUdaje/Ukonceni"),
            "em_technik": kod("t", t("EmisniCast/OdpovednaOsoba")),
            "em_od": t("EmisniCast/CasoveUdaje/Zahajeni"), "em_do": t("EmisniCast/CasoveUdaje/Ukonceni"),
            "druh": t("DruhProhlidky"), "rozsah": t("RozsahProhlidky"),
            "kategorie": t("Vozidlo/Kategorie"), "znacka": t("Vozidlo/Znacka"),
            "zavad_v_casti": len(p.findall("TechnickaCast/ZavadaSeznam/Zavada")),
            "model": t("Vozidlo/ObchodniOznaceni"), "registrace": (t("Registrace/DatumPrvniRegistrace") or "")[:7],
            "najezd": t("Vysledek/Odometr"), "palivo": t("EmisniCast/ZakladniPalivo"),
            "zavad": len(tech), "vaznych": sum(z in "BC" for _, z in tech if z), "zavad_emise": len(zav) - len(tech),
            "vysledek": t("Vysledek/VysledekCelkovy"),
        })
        p.clear()
    return pd.DataFrame(r)


def den(v):
    d = prohlidky(stahni(v["url"]), v["den"])
    for s in ("od", "do", "em_od", "em_do"):
        d[s] = pd.to_datetime(d[s].str[:19], errors="coerce")
    d["najezd"] = pd.to_numeric(d.najezd, errors="coerce")
    d["ucici"] = v["ucici"]
    return d


def main():
    dny = json.loads((DATA / "dny.json").read_text())
    casti = []
    with Pool(2, nastav, (secrets.token_bytes(32),)) as pool:
        for i, d in enumerate(pool.imap(den, dny), 1):
            casti.append(d)
            print(f"{i}/{len(dny)} {d.den.iloc[0]} {len(d)} prohlídek", flush=True)
    d = pd.concat(casti, ignore_index=True)
    for s in ("stanice", "auto", "technik", "em_technik", "protokol"):
        d[s] = d[s].astype("string")
    osoby = pd.concat([d.technik, d.em_technik]).dropna().drop_duplicates().sample(frac=1)
    cislo = pd.Series(range(len(osoby)), index=osoby)
    d["technik"], d["em_technik"] = d.technik.map(cislo).astype("Int32"), d.em_technik.map(cislo).astype("Int32")
    for s in ("stanice", "auto"):
        u = d[s].dropna().drop_duplicates().sample(frac=1)
        d[s] = d[s].map(pd.Series(range(len(u)), index=u)).astype("Int32")
    d.drop(columns="protokol").to_parquet(DATA / "zkouska.parquet")
    print("uloženo", d.shape)


if __name__ == "__main__":
    main()
