"""Společné načítání. Kandidáti se VŽDY načítají bez POR_STR_HL (zakrytí hlavního výsledku)."""
import os
from pathlib import Path
import polars as pl
KOREN = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("LOSOVANI_DATA", KOREN / "data"))
ROKY = [2006, 2010, 2014, 2018, 2022, 2026]
SEMINKO = 20261224
def _csv(rok, co):
    f = DATA / f"csu/kv{rok}_reg/csv_od/{co}.csv"
    raw = f.read_bytes()
    try: raw.decode("utf-8")
    except UnicodeDecodeError: raw = raw.decode("cp1250").encode()
    return pl.read_csv(raw, infer_schema_length=0, truncate_ragged_lines=True)
def zastupitelstva(rok):
    return _csv(rok, "kvrzcoco").with_columns(rok=pl.lit(rok))
def kandidati(rok):
    return _csv(rok, "kvrk").drop("POR_STR_HL").with_columns(rok=pl.lit(rok))
def strany(rok):
    """Strany bez vylosovaného čísla."""
    return _csv(rok, "kvros").drop("POR_STR_HL").with_columns(rok=pl.lit(rok))
def strany_s_cislem(rok):
    """Kontrola úplnosti, porovnání s protokoly a hlavni.py. Se starosty spojuje jen hlavni.py --ostry."""
    return _csv(rok, "kvros").with_columns(rok=pl.lit(rok))
