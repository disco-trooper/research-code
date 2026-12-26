"""Ostrý běh podle PLAN.md. Bez souhlasu majitele běží jen s PŘEHOZENÝM rozpisem.

Zkušebně:  uv run ... kod/hlavni.py [--seminko N]
Ostře:     uv run ... kod/hlavni.py --ostry     (vyžaduje soubor sucho-autori/SCHVALENO.txt,
           který založí majitel; bez něj program skončí)
Vypisuje jen souhrnná čísla, nic po jednotlivých autorech.
Autor = jediný podpis na mapě (plán 2). Druhá zkouška skončila ZASTAVIT (málo autorů), studie tím končí;
program zůstává jen jako doklad postupu."""
import argparse, json, sys
from concurrent.futures import ProcessPoolExecutor
from testy import *
from zkouska import _sim

KOREN = DATA.parent
TAUS = (0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 7.0)


def beh(tydny, autor, na, E, P, ctvrtleti=False, vyber=None, posun=0):
    """Test pro daný rozpis; vyber(roz, služby střídání) → maska střídání, která se počítají."""
    roz = Rozpis(tydny, autor, na, ctvrtleti)
    nul = prehod(roz.autor, roz.vrstva, P, 5, SEMINKO)
    st, e = skoky(roz, E / np.nanstd(E, 0), posun)
    if vyber is not None:
        m = vyber(roz, st)
        st, e = st[m], np.ascontiguousarray(e[m])
    rok = np.array([tydny[i].year for i in roz.zac[st]])
    return {"stridani": len(st), **testuj(roz, roz.autor, nul, st, e, rok, na)}


def zaver(h, tau, p_mesic, p_ctvrtleti):
    if h["T"]["p"] <= .05:
        if p_mesic < .01 and p_ctvrtleti > .05:
            return "náznak: nejde oddělit od sezony"
        return "na podepsaném autorovi záleží" if h["P1"]["p"] <= .05 else "náznak bez potvrzení"
    return "rozdíly jsou nejvýš malé" if tau["horni"] < 2 else "nerozhodnuto"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ostry", action="store_true")
    ap.add_argument("--seminko", type=int, default=1)
    ap.add_argument("--prehozeni", type=int, default=9999)
    ap.add_argument("--simulaci", type=int, default=300)
    a = ap.parse_args()
    if a.ostry and not (KOREN / "SCHVALENO.txt").exists():
        sys.exit("Ostrý běh neschválen: chybí sucho-autori/SCHVALENO.txt.")

    tydny, jmena = tydny_studie(), nacti_jmena()
    prijmeni = nacti_autory(tydny)
    autor, na = kody(prijmeni)
    druhy = [set(jmena.get(d, [])) - {a} for d, a in zip(tydny, prijmeni)]
    if not a.ostry:  # přehodit nositele služeb dřív, než se rozpis potká s mapou
        r0 = Rozpis(tydny, autor, na)
        autor = rada_autoru(r0, prehod(r0.autor, r0.vrstva, 1, 50, a.seminko)[0], len(tydny))
    mapa, uk = nacti_mapu(tydny), ukazatele(tydny)
    _, E = zbytky(tydny, uk, mapa)

    roz = Rozpis(tydny, autor, na)
    nul = prehod(roz.autor, roz.vrstva, 499, 5, SEMINKO)
    roz_c = Rozpis(tydny, autor, na, ctvrtleti=True)
    nul_c = prehod(roz_c.autor, roz_c.vrstva, 499, 5, SEMINKO + 2)
    p_mesic = vazba_na_mesic(tydny, roz, prehod(roz.autor, roz.vrstva, 9999, 5, SEMINKO))
    ctvrtleti = beh(tydny, autor, na, E, a.prehozeni, ctvrtleti=True)
    v = {"rezim": "OSTRÝ" if a.ostry else "PŘEHOZENÝ ROZPIS", "hlavni": beh(tydny, autor, na, E, a.prehozeni)}

    fal = prehod(roz.autor, roz.vrstva, a.simulaci, 25, SEMINKO + 1)
    with ProcessPoolExecutor(3) as ex:
        casti = list(ex.map(_sim, [(autor, na, "smes", TAUS, c, nul, nul_c, uk, mapa, 500 + j)
                                   for j, c in enumerate(np.array_split(fal, 6))]))
    sim = {t: np.vstack([c[1][t] for c in casti]) for t in TAUS}
    v["velikost"] = odhad_tau(v["hlavni"]["T"]["hodnota"] - v["hlavni"]["T"]["stred_nul"], sim)
    v["zaver"] = zaver(v["hlavni"], v["velikost"], p_mesic, ctvrtleti["T"]["p"])
    v["p_vazby_na_mesic"], v["ctvrtleti"] = p_mesic, ctvrtleti

    dve = np.array([len(jmena.get(d, [])) >= 2 for d in tydny])
    i0 = lambda r, st: r.zac[st]
    narod = np.repeat(E.mean(1, keepdims=True), NR, 1)
    v["doplnky"] = {
        "bez_dvou_jmen": beh(tydny, autor, na, E, 1999, vyber=lambda r, st: ~dve[i0(r, st)] & ~dve[i0(r, st) - 1]),
        "bez_plynuleho_predani": beh(tydny, autor, na, E, 1999, vyber=lambda r, st: np.array(
            [prijmeni[i] not in druhy[i - 1] for i in i0(r, st)])),
        "prumer_regionu": beh(tydny, autor, na, narod, 1999),
        "bez_jednotydennich": beh(tydny, autor, na, E, 1999, vyber=lambda r, st: (r.delka[st] > 1) & (r.delka[st - 1] > 1)),
        "F3_tyden_pred": beh(tydny, autor, na, E, 1999, posun=-1, vyber=lambda r, st: r.delka[st - 1] > 1)}
    text = json.dumps(v, ensure_ascii=False, indent=1, default=float)
    if a.ostry:
        (KOREN / "vysledky" / "hlavni.json").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
