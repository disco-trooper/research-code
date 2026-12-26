"""Krok 1b: rozdělení stanic podle dobových pramenů. Nečte žádné teploty.

A = místa staveb těžkého průmyslu (oddíl I, NKTP) v usnesení SNK SSSR z 23. 4. 1933 "Ob udarnych strojkach na 1933 god"
B = 71 měst nad 100 tis. obyvatel k 1. 1. 1936 (brožura Vsesojuznaja perepis naselenija 1937, s. 52-53)
C = nová města tamtéž, s. 54 (jen pro vyloučení z odlehlých)
Pravidlo (určeno předem): průmyslová <= 25 km od místa A nebo B; odlehlá >= 100 km od všech míst A, B i C;
mimo SSSR = za hranicemi z let 1931 až září 1939; zbytek nezařazen. Použitelná = TMAX i TMIN aspoň 80 % dnů období.
"""
import csv, hashlib, json, sys
from datetime import datetime
import numpy as np
from spolecne import *

A = """Horlivka UA;Makiyivka UA;Kadiyivka UA;Lysychansk UA;Prokop'yevsk RU;Kiselëvsk RU;Leninsk-Kuznetsky RU;Kemerovo RU;Anzhero-Sudzhensk RU;Belovo RU;Osinniki RU;Cheremkhovo RU;Bukachacha RU;Shchëkino RU;Novomoskovsk RU;Partizansk RU;Kizel RU;Chelyabinsk RU;Artëm RU;Raychikhinsk RU;Sulyukta KG;Kok-Janggak@41.03@73.20 KG;Karagandy KZ;Chystyakove UA;Khrustalnyi UA;Gukovo RU;Novoshakhtinsk RU;Belaya Kalitva RU;Baku AZ;Groznyy RU;Maykop RU;Saratov RU;Khabarovsk RU;Magnitogorsk RU;Novokuznetsk RU;Zaporizhzhya UA;Kamianske UA;Elektrostal' RU;Zlatoust RU;Pervoural'sk RU;Volgograd RU;Shymkent KZ;Chusovoy RU;Krasnoural'sk RU;Dnipro UA;Volkhov RU;Tikhvin RU;Vladikavkaz RU;Verkhniy Ufaley RU;Moscow RU;Yekaterinburg RU;Kramatorsk UA;Nizhniy Novgorod RU;Luhansk UA;Kharkiv UA;Nizhniy Tagil RU;Taganrog RU;Perm RU;Berezniki RU;Kirovgrad RU;Kirovsk RU;Satka RU;Pokrovsk UA;Bogdanovich RU;Krasnohorivka UA;Asbest RU;Chirchiq UZ;Yerevan AM;Mariupol UA;Kerch UA;Nikopol UA;Kryvyi Rih UA;Lipetsk RU;Tula RU;Yenakiieve UA"""
B = """Moscow RU;Saint Petersburg RU;Almaty KZ;Arkhangel'sk RU;Astrakhan RU;Ashgabat TM;Baku AZ;Barnaul RU;Vitebsk BY;Vladivostok RU;Voronezh RU;Luhansk UA;Homyel' BY;Nizhniy Novgorod RU;Groznyy RU;Kamianske UA;Dnipro UA;Zaporizhzhya UA;Zlatoust RU;Ivanovo RU;Izhevsk RU;Irkutsk RU;Kazan RU;Tver RU;Karagandy KZ;Kemerovo RU;Kyiv UA;Kirov RU;Krasnodar RU;Krasnoyarsk RU;Samara RU;Kursk RU;Magnitogorsk RU;Makiyivka UA;Mariupol UA;Minsk BY;Murmansk RU;Nizhniy Tagil RU;Mykolayiv UA;Novosibirsk RU;Odesa UA;Omsk RU;Orenburg RU;Vladikavkaz RU;Penza RU;Perm RU;Prokop'yevsk RU;Poltava UA;Rostov-na-Donu RU;Rybinsk RU;Samarkand UZ;Saratov RU;Yekaterinburg RU;Semey KZ;Simferopol UA;Smolensk RU;Volgograd RU;Donetsk UA;Novokuznetsk RU;Taganrog RU;Tambov RU;Tashkent UZ;Tbilisi GE;Tomsk RU;Tula RU;Ufa RU;Khabarovsk RU;Kharkiv UA;Chelyabinsk RU;Yerevan AM;Yaroslavl RU"""
C = "Dushanbe TJ;Komsomolsk-on-Amur RU;Igarka RU;Neftegorsk RU"


def souradnice():
    """Zeměpisné souřadnice z GeoNames cities500 (CC BY 4.0); výsledek se ukládá do data/mesta.csv."""
    cil = DATA / "mesta.csv"
    if not cil.exists():
        geo, chybi = {}, []
        for l in open(sys.argv[1], encoding="utf-8"):
            p = l.split("\t")
            for nm in {p[1], p[2], *p[3].split(",")}:
                k = (nm.lower().replace("’", "'"), p[8])
                if k not in geo or int(p[14]) > geo[k][2]:
                    geo[k] = (float(p[4]), float(p[5]), int(p[14]), p[1])
        with open(cil, "w", newline="") as f:
            w = csv.writer(f); w.writerow(["zdroj", "mesto", "stat", "lat", "lon", "geonames"])
            for z, s in (("A", A), ("B", B), ("C", C)):
                for m in s.split(";"):
                    nm, st = m.strip().rsplit(" ", 1)
                    if "@" in nm:  # ručně zadané souřadnice malých míst
                        nm, la, lo = nm.split("@"); g = (float(la), float(lo), 0, "ručně")
                    else:
                        g = geo.get((nm.lower(), st))
                    if not g:
                        chybi.append(m); continue
                    w.writerow([z, nm, st, g[0], g[1], g[3]])
        if chybi:
            cil.unlink(); sys.exit("nenalezeno: " + "; ".join(chybi))
    return [(r["zdroj"], r["mesto"], float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(cil))]


def km(a, b, c, d):
    a, b, c, d = map(np.radians, (a, b, c, d))
    return 12742 * np.arcsin(np.sqrt(np.sin((c - a) / 2) ** 2 + np.cos(a) * np.cos(c) * np.sin((d - b) / 2) ** 2))


def v_sssr(sid, la, lo):
    z = sid[:2]
    if z not in "RS UP KZ UZ TX KG TI BO MD AM AJ GG".split():
        return False
    return not ((z == "RS" and lo < 23 and lo > 0 and la < 56)                    # Kaliningrad
                or (z == "RS" and la < 50 and 141.5 < lo < 145)                    # jižní Sachalin
                or (z == "RS" and la < 50.87 and 145 <= lo < 156.6)                # Kurily
                or (z == "RS" and 60.2 < la < 62.6 and 27.5 < lo < 31.0)           # Vyborg, Sortavala
                or (z == "RS" and la > 69 and 28 < lo < 31.8)                      # Pečenga
                or (z == "RS" and la < 52.7 and 88.8 < lo < 98.9)                  # Tuva
                or (z == "RS" and la < 58.2 and 27 < lo < 28.4 and la > 56.8)      # Pečory
                or (z == "UP" and (lo < 26.2 or (la > 50.2 and lo < 26.8) or (la < 46.2 and lo < 29.9)))
                or (z == "BO" and lo < 27.0) or (z == "MD" and lo < 29.3))


if __name__ == "__main__":
    mesta = souradnice()
    radky = []
    for r in csv.DictReader(open(DATA / "pokryti.csv")):
        if float(r["podil_dnu"]) < .8:
            continue
        la, lo = float(r["lat"]), float(r["lon"])
        d = sorted((float(km(la, lo, m[2], m[3])), m[1], m[0]) for m in mesta)
        ab = next(x for x in d if x[2] in "AB")
        sk = ("mimo_SSSR" if not v_sssr(r["id"], la, lo) else "prumyslova" if ab[0] <= 25
              else "odlehla" if d[0][0] >= 100 else "nezarazena")
        tezky = any(x[2] == "A" and x[0] <= 25 for x in d)
        radky.append([r["id"], r["jmeno"], la, lo, r["podil_dnu"], sk, int(tezky), ab[1], round(ab[0], 1)])
    radky.sort(key=lambda x: (x[5], x[0]))
    cil = DATA / "seznam_stanic.csv"
    with open(cil, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("id jmeno lat lon podil_dnu skupina tezky_prumysl_A nejblizsi_mesto km".split())
        w.writerows(radky)
    h = hashlib.sha256(cil.read_bytes()).hexdigest()
    zam = DATA / "seznam_stanic.zamek.json"
    if not zam.exists():
        zam.write_text(json.dumps({"sha256": h, "zmrazeno": datetime.now().isoformat(timespec="seconds")}))
    assert json.loads(zam.read_text())["sha256"] == h, "seznam se liší od zmrazeného"
    for s in ("prumyslova", "odlehla", "nezarazena", "mimo_SSSR"):
        print(s, sum(x[5] == s for x in radky))
    print("z průmyslových u místa těžkého průmyslu (A):", sum(x[5] == "prumyslova" and x[6] for x in radky), "| sha256", h[:16])
