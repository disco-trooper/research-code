"""Zkouška a)–e). HLAVNÍ VÝSLEDEK SE TU NEPOČÍTÁ: skutečný rozpis se nikdy nespojí se skutečnou mapou.
Se skutečným rozpisem se počítá jen úplnost, podpisy a počasí (c); mapa jen bez autorů (d)
nebo s přehozeným či posunutým rozpisem (e)."""
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from testy import *

VYSL = DATA.parent / "vysledky"
TAUS = (0.5, 1.0, 1.5, 2.0, 3.0, 5.0)


def podpisy(jmena):
    raw = json.loads((DATA / "podpisy.json").read_text())
    znama = {x for j in jmena.values() for x in j}
    v = Counter()
    for k, radky in raw.items():
        d = dt.datetime.strptime(k, "%Y%m%d").date()
        sk = "dve" if len(jmena[d]) >= 2 else "jedno"
        v[sk + "_vzorek"] += 1
        text = " ".join(radky or [])
        slova = set(re.findall(r"[a-z'-]+", unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()))
        pod = slova & znama
        if len(pod) != 1:
            v[sk + ("_vic_podpisu" if pod else "_bez_podpisu")] += 1
            continue
        v[sk + "_jediny_podpis"] += 1
        p = pod.pop()
        v[sk + "_shoda_prvni"] += p == jmena[d][0]
        v[sk + "_shoda_druhy"] += p in jmena[d][1:]
    return dict(v)


def uplnost(tydny, jmena, mapa, roz):
    n = len(tydny)
    ok = ~np.isnan(mapa).any((1, 2))
    st = roz.stridani
    plati = [s for s in st if ok[roz.zac[s]] and ok[roz.zac[s] - 1]]
    sluzby = Counter(roz.autor.tolist())
    prevzeti = Counter(roz.autor[plati].tolist())
    po2 = [d.year for d in tydny if len(jmena.get(d, [])) >= 2]
    v = lambda c, m: sum(x >= m for x in c.values())
    obd = [{int(a) for a, z in zip(roz.autor, roz.zac) if (tydny[z].year <= 2012) == b} for b in (True, False)]
    return {"tydnu": n, "bez_jmena": sum(not jmena.get(d) for d in tydny), "bez_mapy": int((~ok).sum()),
            "dve_a_vic_jmen": len(po2), "dve_jmena_po_letech": dict(sorted(Counter(po2).items())),
            "hlavnich_autoru": len(sluzby), "sluzeb": len(roz.zac), "stridani": len(plati),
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


def _sim(arg):
    autor, na, druh, taus, falesne, nul, uk, mapa, sem = arg
    tydny = tydny_studie()
    return druh, simulace(Rozpis(tydny, autor, na), tydny, uk, mapa, nul, falesne, taus, druh, sem)


def mez80(taus, sila):
    for i in range(len(taus)):
        if sila[i] >= .8:
            if i == 0:
                return taus[0]
            return float(np.interp(.8, sila[i - 1:i + 1], taus[i - 1:i + 1]))
    return None


def main():
    tydny, jmena = tydny_studie(), nacti_jmena()
    autor, na = hlavni_autori(tydny, jmena)
    autor = np.array(autor)
    roz = Rozpis(tydny, autor, na)
    mapa, uk = nacti_mapu(tydny), ukazatele(tydny)
    nul = prehod(roz.autor, roz.vrstva, 9999, 5, SEMINKO)
    v = {"a_podpisy": podpisy(jmena), "b_uplnost": uplnost(tydny, jmena, mapa, roz)}
    v["b_uplnost"]["shoda_prehozenych_se_skutecnym"] = float((nul[:200] == roz.autor).mean())
    v["c_rozpis_a_pocasi"] = pocasi_a_rozpis(tydny, uk, roz, nul)
    v["d_predpoved"], E = predpoved(tydny, uk, mapa)
    print(json.dumps(v, ensure_ascii=False, indent=1, default=float), flush=True)

    rng = np.random.default_rng(SEMINKO)
    posuny = rng.choice(np.arange(26, len(tydny) - 25), 300, replace=False)
    # falešné rozpisy pro simulaci: každý z jiného řetězce než srovnávací sada
    fal = prehod(roz.autor, roz.vrstva, 210, 25, SEMINKO + 1)
    with ProcessPoolExecutor(3) as ex:
        f2 = np.array(sum(ex.map(posunute, [(autor, na, E, c, SEMINKO) for c in np.array_split(posuny, 3)]), []))
        prace = [(autor, na, d, (0.0,) + TAUS if d == "smes" else TAUS, c, nul[:499], uk, mapa, 1000 * i + j)
                 for i, d in enumerate(("smes", "spolecny", "regionalni")) for j, c in enumerate(np.array_split(fal, 7))]
        sila = {}
        for druh, r in ex.map(_sim, prace):
            for t, x in r.items():
                sila.setdefault(druh, {}).setdefault(t, []).append(x)
    sila = {d: {t: np.vstack(x) for t, x in s.items()} for d, s in sila.items()}
    e = {"F2_podil_p05": dict(zip(("T", "P1", "P2"), (f2 <= .05).mean(0))), "F2_posunuti": len(f2)}
    for d, s in sila.items():
        e[d] = {str(t): {"T": (x[:, 0] <= .05).mean(), "P1": (x[:, 1] <= .05).mean(), "P2": (x[:, 3] <= .05).mean(),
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
    (VYSL / "zkouska.json").write_text(json.dumps(v, ensure_ascii=False, indent=1, default=float))
    print(json.dumps(e, ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__":
    main()
