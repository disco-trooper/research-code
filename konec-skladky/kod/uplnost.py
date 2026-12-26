"""P2, P3, P6: jen souhrnná úplnost a síla. Nevypisuje počet zavřených ani změny kapacity."""
import json, collections
from spolecne import *
I = {y: info(y) for y in range(2011, 2024)}; T = {y: tuny(y) for y in range(2011, 2024)}
v = vyber(I[2011], T[2011]); z = {r["facility_id"]: r for r in nacti("zarizeni", 2011)}
def znamo(f, t):
    c = t + 2
    if T[c].get(f) is not None: return True                       # tuny v rozhodném roce
    if any(T[y].get(f, 0) > 0 for y in range(c + 1, 2024)): return True   # jela i později
    return any(I[y].get(f, {}).get("is_landfill_open") == "N" for y in range(2012, c + 1))
u = [(f, t) for f, t in v if znamo(f, t)]
def kap(f, t):
    k = lambda y: (cislo(I[y].get(f, {}).get("landfill_capacity")) or 0) > 0
    return k(2011) and any(k(y) for y in range(t, t + 3))
k = sum(kap(f, t) for f, t in u)
m = collections.Counter(vlastnik(z[f]["parent_company"]) or f"bez:{f}" for f, _ in v)
n = len(v); deff = 1 + 0.2 * (sum(x * x for x in m.values()) / n - 1)
se = (0.25 * deff / n) ** .5
op = [f for f, r in I[2011].items() if r["is_landfill_open"] == "Y"]
f2 = [f for f in op if not T[2011].get(f, 0) > 0]
zav = [f for f, r in I[2011].items() if r["is_landfill_open"] == "N" and
       (cislo(r["estimated_yr_of_lndfil_closure"]) or cislo(r["last_yr_lndfil_accepted_waste"]) or 9999) <= 2009]
f1 = [f for f in zav if any(T[y].get(f, 0) > 0 for y in (2011, 2012, 2013))]
# doplňkově: tuny za rok 2011 dohledané i v pozdějších výkazech
poz = {r["facility_id"] for y in range(2012, 2024) for r in nacti("tuny", y)
       if str(r["waste_disp_reporting_year"]) == "2011" and (cislo(r["waste_disposal_qty_ry_by_mthd"]) or 0) > 0}
o = dict(vyber_celkem=n, termin_2012_2021_pred_vyrazenim=sum(2012 <= int(I[2011][f]["estimated_yr_of_lndfil_closure"]) <= 2021 for f in op),
 P2_stav_neznamy=n - len(u), P2_podil=round(1 - len(u) / n, 3), P3_kapacita_chybi=len(u) - k, P3_podil=round(1 - k / len(u), 3),
 vlastniku=len(m), P6_design_efekt=round(deff, 2), P6_nejmensi_rozdil_bodu=round(280 * se, 1),
 F1_zavrenych=len(zav), F1_s_tunami=len(f1), F1_podil=round(len(f1) / len(zav), 3),
 F2_otevrenych=len(op), F2_bez_tun=len(f2), F2_podil=round(len(f2) / len(op), 3), F2_doplnitelne_z_pozdejsich=sum(f in poz for f in f2))
print(json.dumps(o, indent=1)); (D.parent / "vysledky/uplnost.json").write_text(json.dumps(o, indent=1))
