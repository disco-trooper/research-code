"""Vysvětlení rozdílu proti autorovi, spuštěno až po srovnání: stejný výpočet bez pavouků s volnými losy a jen na nich.

uv run --no-project --with polars --with numpy --with numba python rozdil.py
"""

import prepocet

pavouk = prepocet.pavouk


def jen(volne_losy):
    def filtr(matches):
        leaves = pavouk(matches)
        return leaves if leaves is not None and (None in leaves) == volne_losy else None

    return filtr


for volne_losy, jmeno in ((False, "rozdil_bez_volnych_losu.json"), (True, "rozdil_jen_volne_losy.json")):
    prepocet.pavouk = jen(volne_losy)
    prepocet.main(jmeno)
