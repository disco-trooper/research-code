"""Zkouška a)–e) podle plánu 2 (autor = podpis na mapě). HLAVNÍ VÝSLEDEK SE TU NEPOČÍTÁ: skutečný rozpis se nikdy nespojí se skutečnou mapou.
Se skutečným rozpisem se počítá jen úplnost, podpisy a počasí (c); mapa jen bez autorů (d)
nebo s přehozeným či posunutým rozpisem (e)."""
import json, subprocess
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from testy import *

VYSL = DATA.parent / "vysledky"
TAUS = (0.5, 1.0, 1.5, 2.0, 3.0, 5.0)


def shoda_podpisu(jmena):
    """Podpis proti jménům v souhrnu; týdny s jedním jménem jen z nového kontrolního vzorku."""
    nove = set(json.loads((DATA / "vzorek2.json").read_text())["jedno"])
    v = Counter()
    for d, pod in nacti_podpisy().items():
        if len(jmena[d]) == 1 and f"{d:%Y%m%d}" not in nove:
            continue
        sk = "dve" if len(jmena[d]) >= 2 else "jedno_nove"
        v[sk + "_tydnu"] += 1
        v[sk + {0: "_bez_podpisu", 1: "_jediny_podpis"}.get(len(pod), "_vic_podpisu")] += 1
        if len(pod) == 1:
            p = next(iter(pod))
            v[sk + "_v_souhrnu"] += p in jmena[d]
            v[sk + "_prvni"] += p == jmena[d][0]
    return dict(v)


def _vzdalenost(a, b):
    r = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        r2 = [i]
        for k, y in enumerate(b, 1):
            r2.append(min(r[k] + 1, r2[-1] + 1, r[k - 1] + (x != y)))
        r = r2
    return r[-1]


def cteni_z_obrazu():
    """Podpis přečtený z obrázku (tesseract, bez textové vrstvy) proti textové vrstvě."""
    znama = {x for j in nacti_jmena(True).values() for x in j if x.lower() != "staff"}
    podpisy, v, chyby = nacti_podpisy(), Counter(), []
    for k in json.loads((DATA / "vzorek2.json").read_text())["obraz"]:
        t = subprocess.run(["tesseract", DATA / "vyrezy" / f"{k}.png", "-", "--psm", "6"],
                           capture_output=True, text=True).stdout
        radky = [x.strip() for x in re.sub(r"(?i)authors?\W*:?", "", t).splitlines() if x.strip()]
        nej = min(((_vzdalenost(r.lower(), z.lower()), z) for r in radky for z in znama), default=(99, ""))
        pod = podpisy[dt.datetime.strptime(k, "%Y%m%d").date()]
        ok = nej[0] <= 2 and pod == {klic_jmena(nej[1])}
        v["map"] += 1
        v["shoda"] += ok
        v["presne_do_pismene"] += ok and nej[0] == 0
        if not ok:
            chyby.append(k)
    return {**v, "neshoda_tydny": chyby}


def uplnost(tydny, jmena, prijmeni, mapa, roz, nul):
    n = len(tydny)
    ok = ~np.isnan(mapa).any((1, 2))
    st = roz.stridani
    plati = [s for s in st if ok[roz.zac[s]] and ok[roz.zac[s] - 1]]
    sluzby = Counter(roz.autor[roz.nova].tolist())
    prevzeti = Counter(roz.autor[plati].tolist())
    v = lambda c, m: sum(x >= m for x in c.values())
    obd = [{int(a) for a, z in zip(roz.autor, roz.zac) if (tydny[z].year <= 2012) == b} for b in (True, False)]
    druhy = lambda i: set(jmena.get(tydny[i], [])) - {prijmeni[i]}
    dv = [roz.zac[s] for s in plati if druhy(roz.zac[s] - 1)]
    return {"tydnu": n, "autor_neznamy": sum(a is None for a in prijmeni), "bez_mapy": int((~ok).sum()),
            "autoru": len(sluzby), "sluzeb": int(roz.nova.sum()), "stridani": len(plati),
            "rozdelenych_mezerou": int((~roz.nova).sum()),
            "stridani_po_tydnu_dvojice": len(dv),
            "z_toho_novy_byl_druhy": sum(prijmeni[i] in druhy(i - 1) for i in dv),
            "z_toho_odchazejici_zustal_druhy": sum(prijmeni[i - 1] in druhy(i) for i in dv),
            "p_vazby_na_mesic": vazba_na_mesic(tydny, roz, nul),
            "delky_sluzeb": dict(sorted(Counter(roz.delka.tolist()).items())),
            "autoru_s_40_sluzbami": v(sluzby, 40), "autoru_s_20_sluzbami": v(sluzby, 20),
            "sluzeb_8_a_9_autora": sorted(sluzby.values(), reverse=True)[7:9],
            "autoru_s_40_prevzetimi": v(prevzeti, 40), "autoru_v_obou_obdobich": len(obd[0] & obd[1]),
            "vrstev": int(roz.vrstva.max() + 1)}


def pocasi_a_rozpis(tydny, uk, roz, nul):
    """c) úroveň ukazatelů v týdnu před službou podle přebírajícího; F1 změna ukazatelů při střídání."""
    U = np.hstack([uk[k] for k in ("bilance13", "bilance26", "bilance52", "zasoba")])
    Z = np.hstack([np.diff(uk[k], axis=0, prepend=np.nan) for k in ("bilance4", "bilance13", "zasoba")]
                  + [uk["bilance1"]])
    s = np.array([i for i in range(len(roz.zac)) if roz.zac[i] > 0])
    e = U[roz.zac[s] - 1]
    for v in np.unique(roz.vrstva[s]):  # odečíst průměr pololetí
        m = roz.vrstva[s] == v
        e[m] -= e[m].mean(0)
    e /= e.std(0)

    def T(aut):
        S = np.zeros((len(aut), roz.na, e.shape[1]))
        N = np.zeros((len(aut), roz.na))
        for p in range(len(aut)):
            np.add.at(S[p], aut[p, s], e)
            N[p] = np.bincount(aut[p, s], minlength=roz.na)
        return stat_T(S, N)
    t, n = T(roz.autor[None])[0], T(nul)
    st, ez = skoky(roz, Z / np.nanstd(Z, 0))
    tz = stat_T(*soucty(roz.autor[None], st, ez, roz.na))[0]
    nz = stat_T(*soucty(nul, st, ez, roz.na))
    return {"uroven_pred_sluzbou": {"T": t, "stred_nul": n.mean(), "p": p_hodnota(t, n)},
            "F1_zmena_pri_stridani": {"T": tz, "stred_nul": nz.mean(), "p": p_hodnota(tz, nz)}}


def predpoved(tydny, uk, mapa):
    Y, E = zbytky(tydny, uk, mapa)
    ok = ~np.isnan(E)
    r2 = [1 - (E[ok[:, r], r] ** 2).sum() / ((Y[ok[:, r], r] - Y[ok[:, r], r].mean()) ** 2).sum() for r in range(NR)]
    Yc = np.where(ok, Y - np.array([Y[ok[:, r], r].mean() for r in range(NR)]), 0)
    # samotné počasí proti samotné předchozí mapě
    nul_uk = {k: np.zeros_like(v) for k, v in uk.items()}
    _, E0 = zbytky(tydny, nul_uk, mapa)
    ss = lambda x: float(np.nansum(np.where(ok, x, 0) ** 2))
    C = np.corrcoef(E[ok.all(1)].T)
    ar = [np.corrcoef(E[ok[:, r], r][1:], E[ok[:, r], r][:-1])[0, 1] for r in range(NR)]
    return {"R2_souhrn": 1 - ss(E) / ss(Yc), "R2_bez_pocasi": 1 - ss(E0) / ss(Yc), "R2_regiony": r2,
            "sd_zmeny": np.nanstd(Y, 0).tolist(), "sd_zbytku": np.nanstd(E, 0).tolist(),
            "prumerna_korelace_regionu": float(C[np.triu_indices(NR, 1)].mean()),
            "souslednost_zbytku": float(np.mean(ar))}, E


def posunute(arg):
    """F2: rozpis posunutý o k týdnů (aspoň 26), test proti přehazování téhož posunutého rozpisu."""
    autor, na, E, posuny, sem = arg
    tydny, out = tydny_studie(), []
    for k in posuny:
        roz = Rozpis(tydny, np.roll(autor, k), na)
        nul = prehod(roz.autor, roz.vrstva, 499, 5, sem + int(k))
        st, e = skoky(roz, E / np.nanstd(E, 0))
        v = testuj(roz, roz.autor, nul, st, e, np.array([tydny[i].year for i in roz.zac[st]]), na)
        out.append([v[x]["p"] for x in ("T", "P1", "P2")])
    return out


def vymyslene(arg):
    """F4: skutečný rozpis na vymyšlené mapě bez vlivu autora, s chybou podle měsíce a pololetí."""
    autor, na, sd, nul, pocet, sem = arg
    tydny, rng, out = tydny_studie(), np.random.default_rng(sem), []
    roz = Rozpis(tydny, autor, na)
    mes = np.array([d.month - 1 for d in tydny])
    pol = np.unique([pololeti(d) for d in tydny], return_inverse=True)[1]
    for _ in range(pocet):
        E = (rng.standard_normal((12, NR))[mes] + rng.standard_normal((pol.max() + 1, NR))[pol]
             + rng.standard_normal((len(tydny), NR)) * sd)
        st, e = skoky(roz, E / E.std(0))
        v = testuj(roz, roz.autor, nul, st, e, np.array([tydny[i].year for i in roz.zac[st]]), na)
        out.append([v[x]["p"] for x in ("T", "P1", "P2")])
    return out


def _sim(arg):
    autor, na, druh, taus, falesne, nul, nul_c, uk, mapa, sem = arg
    tydny = tydny_studie()
    return druh, simulace(Rozpis(tydny, autor, na), tydny, uk, mapa, nul, nul_c, falesne, taus, druh, sem)


def mez80(taus, sila):
    for i in range(len(taus)):
        if sila[i] >= .8:
            if i == 0:
                return taus[0]
            return float(np.interp(.8, sila[i - 1:i + 1], taus[i - 1:i + 1]))
    return None


def main():
    tydny, jmena = tydny_studie(), nacti_jmena()
    prijmeni = nacti_autory(tydny)
    autor, na = kody(prijmeni)
    roz = Rozpis(tydny, autor, na)
    mapa, uk = nacti_mapu(tydny), ukazatele(tydny)
    nul = prehod(roz.autor, roz.vrstva, 9999, 5, SEMINKO)
    v = {"a_cteni_z_obrazu": cteni_z_obrazu(), "a_podpis_a_souhrn": shoda_podpisu(jmena),
         "b_uplnost": uplnost(tydny, jmena, prijmeni, mapa, roz, nul)}
    v["b_uplnost"]["shoda_prehozenych_se_skutecnym"] = float((nul[:200] == roz.autor).mean())
    v["c_rozpis_a_pocasi"] = pocasi_a_rozpis(tydny, uk, roz, nul)
    v["d_predpoved"], E = predpoved(tydny, uk, mapa)
    print(json.dumps(v, ensure_ascii=False, indent=1, default=float), flush=True)

    rng = np.random.default_rng(SEMINKO)
    posuny = rng.choice(np.arange(26, len(tydny) - 25), 300, replace=False)
    # falešné rozpisy pro simulaci: každý z jiného řetězce než srovnávací sada
    fal = prehod(roz.autor, roz.vrstva, 210, 25, SEMINKO + 1)
    roz_c = Rozpis(tydny, autor, na, ctvrtleti=True)
    nul_c = prehod(roz_c.autor, roz_c.vrstva, 499, 5, SEMINKO + 2)
    sd = np.nanstd(E, 0)
    with ProcessPoolExecutor(3) as ex:
        f4 = np.array(sum(ex.map(vymyslene, [(autor, na, sd, nul[:499], 250, 77 + i) for i in range(4)]), []))
        f2 = np.array(sum(ex.map(posunute, [(autor, na, E, c, SEMINKO) for c in np.array_split(posuny, 3)]), []))
        prace = [(autor, na, d, (0.0,) + TAUS if d == "smes" else TAUS, c, nul[:499], nul_c, uk, mapa, 1000 * i + j)
                 for i, d in enumerate(("smes", "spolecny", "regionalni", "dvojice")) for j, c in enumerate(np.array_split(fal, 7))]
        sila = {}
        for druh, r in ex.map(_sim, prace):
            for t, x in r.items():
                sila.setdefault(druh, {}).setdefault(t, []).append(x)
    sila = {d: {t: np.vstack(x) for t, x in s.items()} for d, s in sila.items()}
    e = {"F2_podil_p05": dict(zip(("T", "P1", "P2"), (f2 <= .05).mean(0))), "F2_posunuti": len(f2),
         "F4_podil_p05": dict(zip(("T", "P1", "P2"), (f4 <= .05).mean(0))), "F4_map": len(f4)}
    for d, s in sila.items():
        e[d] = {str(t): {"T": (x[:, 0] <= .05).mean(), "P1": (x[:, 1] <= .05).mean(), "P2": (x[:, 3] <= .05).mean(),
                         "T_ctvrtleti": (x[:, 4] <= .05).mean(),
                         "T_i_P1": ((x[:, 0] <= .05) & (x[:, 1] <= .05)).mean()} for t, x in s.items()}
        e[d]["tau_80"] = mez80(TAUS, [(s[t][:, 0] <= .05).mean() for t in TAUS])
        e[d]["tau_80_s_potvrzenim"] = mez80(TAUS, [((s[t][:, 0] <= .05) & (s[t][:, 1] <= .05)).mean() for t in TAUS])
    # odhad velikosti: polovina simulací jako stupnice, druhá polovina jako zkouška
    s = sila["smes"]
    st = {t: x[::2] for t, x in s.items()}
    e["odhad_velikosti"] = {}
    for t in (0.0, 1.0, 2.0, 3.0):
        o = [odhad_tau(p, st) for p in s[t][1::2, 2]]
        e["odhad_velikosti"][str(t)] = {"median": float(np.median([x["tau"] for x in o])),
                                        "pokryti_90": float(np.mean([x["dolni"] <= t <= x["horni"] for x in o])),
                                        "median_horni_meze": float(np.median([x["horni"] for x in o]))}
    v["e_falesne_a_citlivost"] = e
    (VYSL / "zkouska-2.json").write_text(json.dumps(v, ensure_ascii=False, indent=1, default=float))
    print(json.dumps(e, ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main()
