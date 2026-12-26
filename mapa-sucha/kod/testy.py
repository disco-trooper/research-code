"""Hlavní test, potvrzení, vkládání umělého sklonu a odhad velikosti. Sdílí zkouška i ostrý běh."""
from spolecne import *


def testuj(roz, autori, nul, st, e, rok, na):
    """autori: skutečný nositel služeb; nul: přehozené rozpisy. Vrací hodnoty T, P1, P2 a jejich p."""
    casti = {"vse": np.ones(len(st), bool), "sude": rok % 2 == 0, "liche": rok % 2 == 1,
             "do2012": rok <= 2012, "od2013": rok >= 2013}
    s = {}
    for k, m in casti.items():
        s[k] = soucty(autori[None], st[m], e[m], na), soucty(nul, st[m], e[m], na)
    out = {}
    for nazev, f in (("T", lambda i: stat_T(*s["vse"][i])),
                     ("P1", lambda i: stat_P(*s["sude"][i], *s["liche"][i])),
                     ("P2", lambda i: stat_P(*s["do2012"][i], *s["od2013"][i]))):
        t, n = f(0)[0], f(1)
        out[nazev] = {"hodnota": float(t), "stred_nul": float(n.mean()), "p": float(p_hodnota(t, n))}
    return out


def sklony(rng, na, druh):
    """Umělé sklony autorů s jednotkovou odchylkou; druh: smes | spolecny | regionalni."""
    g, h = rng.standard_normal((na, 1)), rng.standard_normal((na, NR))
    return {"smes": np.sqrt(.5) * (g + h), "spolecny": np.repeat(g, NR, 1), "regionalni": h}[druh]


def vloz(mapa, tydny_autor, b):
    """Posune hranice stupňů o sklon autora týdne (body DSCI). Bez existující hranice není co posunout."""
    d = np.where((tydny_autor >= 0)[:, None], b[np.maximum(tydny_autor, 0)], 0.0)
    w = mapa * (100 - mapa)
    soucet = w.sum(2, keepdims=True)
    w = np.divide(w, soucet, out=np.zeros_like(w), where=soucet > 0)
    nova = np.clip(mapa + d[..., None] * w, 0, 100)
    return np.where(np.isnan(mapa), np.nan, np.minimum.accumulate(nova, axis=2))


def rada_autoru(roz, autori, n):
    """Kódy služeb zpět na týdny."""
    a = np.full(n, -1)
    for z, d, k in zip(roz.zac, roz.delka, autori):
        a[z:z + d] = k
    return a


def simulace(roz, tydny, uk, mapa, nul, nul_c, falesne, taus, druh, seminko):
    """Pro každé τ a falešný rozpis: p T, p P1, přebytek T, p P2 a p T při přehazování ve čtvrtletí (nul_c);
    vše včetně nového učení předpovědi. Druh „dvojice“: podepsaný má poloviční váhu, druhou polovinu
    náhodný kolega z téhož pololetí."""
    rng = np.random.default_rng(seminko)
    out = {t: [] for t in taus}
    for f in falesne:
        b1 = sklony(rng, roz.na, "smes" if druh == "dvojice" else druh)
        a = rada_autoru(roz, f, len(tydny))
        if druh == "dvojice":  # každá služba dostane vlastní sklon: průměr podepsaného a kolegy
            kolega = f.copy()
            for i in range(len(f)):
                k = f[(roz.vrstva == roz.vrstva[i]) & (f != f[i])]
                kolega[i] = rng.choice(k) if len(k) else f[i]
            b1 = (b1[f] + b1[kolega]) / 2
            a = rada_autoru(roz, np.arange(len(f)), len(tydny))
        for t in taus:
            _, E = zbytky(tydny, uk, vloz(mapa, a, t * b1))
            st, e = skoky(roz, E / np.nanstd(E, 0))
            rok = np.array([tydny[i].year for i in roz.zac[st]])
            v = testuj(roz, f, nul, st, e, rok, roz.na)
            out[t].append((v["T"]["p"], v["P1"]["p"], v["T"]["hodnota"] - v["T"]["stred_nul"], v["P2"]["p"],
                           p_hodnota(v["T"]["hodnota"], stat_T(*soucty(nul_c, st, e, roz.na)))))
    return {t: np.array(x) for t, x in out.items()}


def odhad_tau(prebytek, sim):
    """τ a 90% interval obrácením simulací: sim = {τ: výsledky}; medián a 5. a 95. percentil přebytku T."""
    t = np.array(sorted(sim))
    q = np.array([np.quantile(sim[x][:, 2], (.05, .5, .95)) for x in t])
    q = np.maximum.accumulate(q, 0)
    inv = lambda sl: float(np.interp(prebytek, q[:, sl], t))
    return {"tau": inv(1), "dolni": inv(2), "horni": inv(0), "horni_na_kraji_site": bool(prebytek >= q[-1, 0])}


def vazba_na_mesic(tydny, roz, nul):
    """Drží se autoři uvnitř pololetí určitých měsíců? Jen z rozpisu; p proti přehazování."""
    m = np.array([tydny[i].month - 1 for i in roz.zac])

    def t(a):
        n = np.bincount(a * 12 + m, minlength=roz.na * 12).reshape(roz.na, 12)
        return (n ** 2 / np.maximum(n.sum(1, keepdims=True), 1)).sum()
    return float(p_hodnota(t(roz.autor), np.array([t(x) for x in nul])))
