"""P11: hlavní výpočet jen na umělých záznamech; zámek ostrého běhu."""
import pathlib, random, subprocess, sys
from bbld import narozeni
from datumy import gnd_zaznamy, na_novy, posun, skupina, _greg, _jdn
from jadro import falesne_posuny, spocti


def zaznam(datumy, poznamka="", tag="678"):
    pole = "".join(f'<datafield tag="548"><subfield code="a">{d:02}.{m:02}.{r}-01.01.1950</subfield>'
                   f'<subfield code="4">datx</subfield></datafield>' for r, m, d in datumy)
    pole += '<datafield tag="035"><subfield code="a">(DE-588)1</subfield></datafield>'
    if poznamka:
        kod = "9" if tag == "548" else "b"
        kody = '<subfield code="4">datl</subfield>' if tag == "548" else ""
        pole += f'<datafield tag="{tag}">{kody}<subfield code="{kod}">{poznamka}</subfield></datafield>'
    return gnd_zaznamy(f'<r><record xmlns="http://www.loc.gov/MARC21/slim">{pole}</record></r>')[0]


rng = random.Random(1)
nahodne = lambda: _greg(rng.randrange(_jdn((1700, 3, 1), False), _jdn((1917, 12, 1), False)))
for vlozeno, n in [(0, 300), (15, 300), (30, 300), (60, 300)]:
    osoby = []
    for i in range(n):
        s = nahodne()
        jine = i >= n - 30
        osoby.append((zaznam([s if i < vlozeno else _greg(_jdn(s, False) + 100) if jine else na_novy(s)]), s))
    for _ in range(50):  # přiznaná a dvojí data se starým datem nesmějí do H
        s = nahodne()
        osoby += [(zaznam([s], "Lebensdaten julianisch"), s), (zaznam([s, na_novy(s)]), s),
                  (zaznam([s], "v:Geburtsdatum a. St.", "548"), s), (zaznam([]), s)]
    v = spocti(osoby)
    assert (v["n"], v["tridy"].get("staré", 0), v["tridy"]["jiné"], v["falesny_posun_prumer"]) == (n, vlozeno, 30, 0), v
    assert v["skupiny"] == {"tiché": n, "přiznané": 100, "obě data": 50, "bez data": 50}
    print(f"vloženo {vlozeno}/{n}: vyšlo {v['tridy'].get('staré', 0)}, závěr {v['zaver']}")

# špatný posun jednotlivě: jde do falešných posunů, ne do starých
for s in [(1799, 5, 1), (1850, 5, 1), (1910, 5, 1)]:
    for p in falesne_posuny(s):
        v = spocti([(zaznam([_greg(_jdn(na_novy(s), False) - p)]), s)])
        assert v["tridy"] == {"jiné": 1} and v["falesny_posun_prumer"] > 0
    assert posun(s) not in falesne_posuny(s)

for t in ["geb. 5. (17.) Mai 1813", "5./17.5.1813", "5(17).5.1813", "Geburtsdatum auch 17.05.1813", "alter Stil", "n.St.",
          "Geburtstag auch 17.05.", "Anderslt. Geburtsdatum: 05.06.1815",
          "Geburtsdatum nach gregorian. Kalender"]:
    assert skupina(zaznam([(1813, 5, 5)], t)) == "přiznané", t
for t in ["Pastor in Riga", "Studium an der Académie Julian in Paris", "Sohn von Gregor X", "1.-3. Aufl.", "Stud. in Dorpat 1830-1835; St. Petersburg", "geb. 05.05.1813 in Riga",
          "Wikipedia https://de.wikipedia.org/wiki/Gregor_von_X", "Geburtsdatum: 05.05.1813", "Sterbedatum auch 17.05.1883"]:
    assert skupina(zaznam([(1813, 5, 5)], t)) == "tiché", t

H = '<p class="dates">\n{}<br />\n+ 1900-01-01 a.St.<br /></p>'
for t, druh, s in [("* 1871-12-20 a.St.", "jen staré", (1871, 12, 20)), ("* 1871-12-20 Riga", "neoznačené", None),
                   ("* 1872-01-01 (a.St. 1871-12-20) Riga", "dvojice", (1871, 12, 20)),
                   ("* 1871-12-20 / 1872-01-01 Riga", "dvojice", (1871, 12, 20)),
                   ("* 1871-12-20 a.St. / 1872-01-01 n.St. Riga", "dvojice", (1871, 12, 20)), ("* 1871 Riga", "neúplné", None),
                   ("* 1854-05-22/06-03 Riga", "dvojice", (1854, 5, 22)), ("* 1811-12-12/24", "dvojice", (1811, 12, 12)),
                   ("* 1889-12-26/1890-01-07 Riga", "dvojice", (1889, 12, 26)), ("* Riga, ~ 1711-06-29", "neúplné", None),
                   ("* [Jiný zdroj:1903-12-07] Riga", "neúplné", None)]:
    v = narozeni(H.format(t))
    assert (v["druh"], v["stare"]) == (druh, s), (t, v)
    print(f"  {t:45} {v['druh']}, staré {v['stare']}")

if not (pathlib.Path(__file__).parent.parent / "SCHVALENO").exists():
    r = subprocess.run([sys.executable, pathlib.Path(__file__).with_name("hlavni.py")], capture_output=True, text=True)
    assert r.returncode == 1 and "není schválen" in r.stderr
    print("zámek drží:", r.stderr.strip())
print("vše v pořádku")
