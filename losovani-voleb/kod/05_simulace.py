"""Umělá data: skutečné počty kandidátek k, vymyšlená losování. Skutečná čísla se nečtou."""
import json
import numpy as np
from spolecne import *
def poradi_mezi_zbylymi(cisla):
    """2026: čísla s mezerami -> pořadí mezi zbylými."""
    return {c: i + 1 for i, c in enumerate(sorted(cisla))}
def rozdeleni(p):
    d = np.array([1.0])
    for x in p: d = np.convolve(d, [1 - x, x])
    return d
def kriticka(k, alfa=0.05):
    """Nejmenší počet prvních míst s přesnou jednostrannou p-hodnotou <= alfa."""
    sf = rozdeleni(1 / k)[::-1].cumsum()[::-1]
    return int(np.argmax(sf <= alfa)), sf
def losuj(rng, k, podil):
    """Pro každé losování vyrobí celou permutaci (u 1/10 s mezerou po odmítnuté listině) a vrátí pořadí starosty (listina 0)."""
    vys = np.empty(len(k), int)
    for i, n in enumerate(k):
        mezera = rng.random() < 0.1
        c = rng.permutation(n + mezera)[:n] + 1
        if rng.random() < podil:
            j = int(np.argmin(c)); c[0], c[j] = c[j], c[0]
        vys[i] = poradi_mezi_zbylymi(c.tolist())[int(c[0])]
    return vys
if __name__ == "__main__":
    assert poradi_mezi_zbylymi([2, 5, 3]) == {2: 1, 3: 2, 5: 3}
    k = pl.read_csv(KOREN/"data/pouzitelna_losovani.csv")["k"].to_numpy()
    krit, sf = kriticka(k); rng = np.random.default_rng(SEMINKO); N = 2000
    vys = dict(pripadu=len(k), ocekavani=float((1/k).sum()), kriticky_pocet=krit, presna_hladina=float(sf[krit]), opakovani=N)
    for m in (0.0, 0.01, 0.02, 0.025, 0.03):
        n1 = np.array([(losuj(rng, k, m) == 1).sum() for _ in range(N)])
        sfm = rozdeleni(m + (1 - m) / k)[::-1].cumsum()[::-1]
        vys[f"vlozeno_{m:g}"] = dict(nalez_podil=float((n1 >= krit).mean()), presne=float(sfm[krit]))
        print(m, vys[f"vlozeno_{m:g}"], flush=True)
    # nejmenší podíl s 80% silou a horní mez (95 %) při nulovém odhadu
    for m in np.arange(0.01, 0.04, 0.0005):
        if rozdeleni(m + (1 - m) / k)[krit:].sum() >= 0.8: vys["podil_pro_silu_80"] = float(round(m, 4)); break
    s0 = int(round((1/k).sum()))
    for m in np.arange(0.0, 0.06, 0.0005):
        if rozdeleni(m + (1 - m) / k)[:s0 + 1].sum() <= 0.05: vys["horni_mez_95_pri_nule"] = float(round(m, 4)); break
    print(vys); (KOREN/"vysledky/simulace.json").write_text(json.dumps(vys, ensure_ascii=False, indent=1))
