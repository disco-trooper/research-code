"""Rozpoznání úřadujícího starosty z textu POVOLANI (stejné pravidlo pro všechny roky). Čísla listin se zde nečtou."""
import re
from spolecne import *
# Jiná funkce než úřadující starosta (hledá se kdekoli v textu).
VYLOUCIT = (r"místostarost|mistostarost|náměst|namest|zástup|zastupuj|asisten|sekret|tajemn|poradce|poradkyn|bývalý|bývalá|býv\.|"
  r"byvaly|byvala|emeritní|exstarost|ex starost|ex-starost|vicestarost|vice starost|místo starost|"
  r"sokol|hasič|\bhas\b|sdh|\bshd\b|\bksh|\bosh\b|sh ?čms|\bčhj\b|baráčn|sboru|dobrovoln|kandid|předchozí|minulý|někdejší|pověřen|do roku|volební období|mluvčí|"
  r"úřad starosty|kancelář|v letech|v let\.|řidič starost|1\. místo|\borel\b|\borl[ae]\b|župy|řádu|zastup\w*\.? mládeže")
# Starosta spolku: název spolku hned za slovem starosta. Dřívější starosta: označení hned před ním.
SPOLEK = (r"starost(a|ka) (okresní\w* |krajsk\w+ )?(tj|t\. ?j|jednot|jedn\.|spolku|honebn|kruhu|pravoslavn|tělovýchovn|tělocvičn|myslivec|\w+ okrašlovac)")
DRIVE = r"(dřívější|dříve|někd\.|polistopadový|budoucí|zasloužilý|doživotní( \w+)?) starost"
_ROZSAH = re.compile(r"(?:19|20)\d\d\s*(?:-|–|až|do)\s*(?:[^\W\d]+ )?((?:19|20)?\d\d)\b|\bdo (?:[^\W\d]+ )?((?:19|20)\d\d)\b")
_DEN = re.compile(r"\bdo \d{1,2}\. ?\d{1,2}\.|\bv l\. ?\d\d-\d\d\b")
def skoncil(text, rok):
    """Uvedené funkční období skončilo před rokem voleb (2010-2014, 2014-18, do května 2021, do 27.6.2022)."""
    if _DEN.search(text): return True
    for m in _ROZSAH.finditer(text):
        k = m[1] or m[2]; k = int(k) if len(k) == 4 else (1900 if int(k) > 50 else 2000) + int(k)
        if k < rok: return True
    return False
def oznac(k, z):
    """Vrátí kandidáty s příznakem starosty. Statutární města a Praha: jen primátor; jinde jen starosta."""
    druh = z.select("KODZASTUP", "DRUHZASTUP").unique("KODZASTUP")
    p = pl.col.POVOLANI.fill_null("").str.to_lowercase()
    k = k.join(druh, on="KODZASTUP", how="left")
    ok = ~p.str.contains(VYLOUCIT) & ~p.str.contains(SPOLEK) & ~p.str.contains(DRIVE)
    prim = p.str.contains(r"\bprimátor(ka)?\b") & ok
    star = p.str.contains(r"\bstarost(a|ka)\b") & ok
    k = k.with_columns(starosta=pl.when(pl.col.DRUHZASTUP.is_in(["3","4"])).then(prim).otherwise(star))
    stare = [bool(s) and skoncil(t.lower(), r) for s, t, r in k.select("starosta", pl.col.POVOLANI.fill_null(""), "rok").iter_rows()]
    return k.with_columns(starosta=pl.col.starosta & ~pl.Series(stare, dtype=pl.Boolean))
def radne(z, rok):
    dny = {2006:"20061020",2010:"20101015",2014:"20141010",2018:"20181005",2022:"20220923"}
    return z.filter(pl.col.DATUMVOLEB == dny[rok]) if rok in dny else z
