"""Závěry předem určené ve změně 8 v PLAN.md."""

SKORO_NEMENI = "Vadná mapa tady možnou plochu skoro nemění."
NEROZLISI = "Model nevylučuje rušné moře o mnoho častěji než klidné."
JEN_LODE = (
    "Místa trochu sedí, ale jen proto, že tam vůbec byly lodě. "
    "Velikost čísel nepomáhá."
)
SLEDUJE = "Vyloučení zčásti sleduje provoz."
ZALEZI = "Záleží na způsobu výpočtu."
LISI = "Země se liší, společný závěr není."
MIN_SHODA_PROC = 75  # % posuzovaného moře zemí s verdiktem


def verdikt(L_proc, o: dict) -> str | None:
    """Řádek tabulky; None = rušné nebo klidné moře tvoří pod 1 % W."""
    if L_proc < 3:
        return SKORO_NEMENI
    if not 1 <= o["rusne_proc_W"] <= 99:
        return None
    if o["HF"] < 0.2:
        return NEROZLISI
    return JEN_LODE if o["prinos"] < 0.1 else SLEDUJE


def zaver(hlavni: str | None, varianty: dict[str, str | None]) -> dict:
    jine = [n for n, v in varianty.items() if v is not None and v != hlavni]
    if hlavni is None:
        text = "Verdikt se nedává: rušné nebo klidné moře tvoří pod 1 % W."
    else:
        text = ZALEZI if jine else hlavni
    return dict(
        zaver=text,
        hlavni=hlavni,
        pevny=hlavni is not None and not jine,
        jinak_vyslo={n: varianty[n] for n in jine},
        bez_verdiktu=[n for n, v in varianty.items() if v is None],
    )


def zaver_celku(hlavni, varianty, zeme: dict[str, tuple[str | None, float]]) -> dict:
    """Závěr za více zemí. zeme: hlavní verdikt země a její posuzované moře.

    Věta platí, jen když ji samy mají země s aspoň 75 % posuzovaného moře zemí
    s verdiktem; jinak by průměr mohl zakrýt protichůdné země.
    """
    out = zaver(hlavni, varianty)
    s_verdiktem = {z: x for z, x in zeme.items() if x[0] is not None}
    celkem = sum(w for _, w in s_verdiktem.values())
    stejne = sum(w for v, w in s_verdiktem.values() if v == hlavni)
    shoda = 100 * stejne / celkem if celkem else None
    if hlavni is not None and (shoda is None or shoda < MIN_SHODA_PROC):
        out |= dict(zaver=LISI, pevny=False)
    return out | dict(
        shoda_zemi_proc_W=shoda,
        zeme_s_jinym_verdiktem={
            z: v for z, (v, _) in s_verdiktem.items() if v != hlavni
        },
    )


def pokracovat(zeme: list[tuple[float, float | None]]) -> bool:
    """Další země, když aspoň v jedné je L aspoň 3 % a F aspoň 5 %."""
    return any(L >= 3 and F is not None and F >= 0.05 for L, F in zeme)
