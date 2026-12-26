"""Načtení a výběr podle PLAN.md. Nepočítá, kdo zavřel."""
import json, hashlib, pathlib, re
D = pathlib.Path(__file__).parent.parent / "data"
def nacti(t, rok): return json.loads((D / f"{t}_{rok}.json").read_text())
def cislo(x):
    try: return float(x)
    except (TypeError, ValueError): return None
def info(rok): return {r["facility_id"]: r for r in nacti("info", rok)}
def tuny(rok):
    """Součet tun za rok podle skládky; výkaz má řádek pro každý způsob zjištění."""
    s = {}
    for r in nacti("tuny", rok):
        q = cislo(r["waste_disposal_qty_ry_by_mthd"])
        if str(r["waste_disp_reporting_year"]) == str(rok) and q is not None:
            s[r["facility_id"]] = s.get(r["facility_id"], 0) + q
    return s
def vlastnik(jmeno):
    j = (jmeno or "").split(";")[0].upper()
    j = re.sub(r"\([\d.]+ *%\)", "", j)
    j = re.sub(r"\b(INC|LLC|LP|CORP|CORPORATION|CO|COMPANY|THE)\b|[^A-Z0-9 ]", " ", j)
    return " ".join(j.split()) or None
def otisk(fid): return hashlib.sha256(f"20261224:{fid}".encode()).hexdigest()
def vyber(info11, tuny11):
    v = []
    for f, r in info11.items():
        t = cislo(r["estimated_yr_of_lndfil_closure"])
        if r["is_landfill_open"] == "Y" and t and 2012 <= t <= 2021 and tuny11.get(f, 0) > 0:
            v.append((f, int(t)))
    return sorted(v, key=lambda x: otisk(x[0]))
