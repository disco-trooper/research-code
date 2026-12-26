"""Kontrola příčiny podle oddílu 5 v PLAN.md."""

import numpy as np

ZACATEK = [1, 2, 1, 3, 1, 4, 2, 5, 3, 1, 4, 6, 7]


def od_jihu(radek, sloupec, hodnota):
    """Seřadí nenulové hodnoty od jihu, v řádku od západu. Řádek 0 je na severu."""
    p = np.lexsort((sloupec, -radek))
    return radek[p], hodnota[p]


def podil_nasledniku(radek, hodnota, pocet=100_000, radku=50, posun=None):
    """Podíl hodnot v, pro které je v − 1 (− posun) v témže řádku nebo nejvýš
    `radku` řádků jižněji. Vstup musí být seřazený funkcí od_jihu."""
    radek, hodnota = radek[:pocet], hodnota[:pocet].astype(np.int64)
    hledana = hodnota - 1 - (0 if posun is None else posun[: len(hodnota)])
    naposledy, nalezeno = {}, 0
    hrany = np.flatnonzero(np.diff(radek)) + 1
    for kus in np.split(np.arange(len(radek)), hrany):
        r = int(radek[kus[0]])
        naposledy.update(dict.fromkeys(hodnota[kus].tolist(), r))
        nalezeno += sum(
            naposledy.get(h, r + radku + 1) - r <= radku for h in hledana[kus].tolist()
        )
    return nalezeno / len(hodnota)


def skok(sirka, vaha, znak, rovnobezka=36.0, od=34.5, do=41.0, pas=0.05, vynech=0.1):
    """Skok podílu `znak` na rovnoběžce proti všem ostatním sousedním pásům.

    Vrací skok na rovnoběžce, největší srovnávací skok a jejich počet.
    """
    n = round((do - od) / pas)
    i = np.floor((sirka - od) / pas + 1e-9).astype(int)
    ok = (i >= 0) & (i < n)
    celkem = np.bincount(i[ok], vaha[ok], n)
    podil = np.divide(
        np.bincount(i[ok], vaha[ok] * znak[ok], n),
        celkem,
        out=np.full(n, np.nan),
        where=celkem > 0,
    )
    rozdil = np.diff(podil)  # rozdil[k] je na rovnoběžce od + (k + 1) * pas
    kde = od + (np.arange(n - 1) + 1) * pas
    hlavni = np.argmin(abs(kde - rovnobezka))
    srovnani = rozdil[(abs(kde - rovnobezka) > vynech - pas / 2) & np.isfinite(rozdil)]
    return dict(
        skok=rozdil[hlavni], nejvetsi_jiny=srovnani.max(), srovnani=len(srovnani)
    )
