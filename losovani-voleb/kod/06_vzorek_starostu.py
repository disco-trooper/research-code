"""100 náhodných označených starostů z použitelných losování + podpůrná kontrola mandátu v minulých volbách."""
import json, random
from starosta import *
u = pl.read_csv(KOREN/"data/pouzitelna_losovani.csv", schema_overrides={"KODZASTUP":pl.String,"OSTRANA":pl.String})
d = []
for r in ROKY:
    z = radne(zastupitelstva(r), r); k = oznac(kandidati(r), z).filter(pl.col.starosta)
    if "DATUMVOLEB" in k.columns: k = radne(k, r)
    k = k.join(u.filter(pl.col.rok == r).select("KODZASTUP","OSTRANA","NAZEVZAST","k"), on=["KODZASTUP","OSTRANA"])
    d.append(k.select("rok","KODZASTUP","NAZEVZAST","OKRES","OSTRANA","JMENO","PRIJMENI","VEK","POVOLANI","BYDLISTEN","PORCISLO"))
    if r > 2006:
        m = kandidati(r-4).filter(pl.col.MANDAT.is_in(["1","A"])).select("KODZASTUP","JMENO","PRIJMENI", v0=pl.col.VEK.cast(pl.Int32)).unique()
        j = k.with_columns(v=pl.col.VEK.cast(pl.Int32)).join(m, on=["KODZASTUP","JMENO","PRIJMENI"], how="left").unique(["KODZASTUP","JMENO","PRIJMENI"])
        print(r, "označených", j.height, "mělo mandát z minulých řádných voleb", j.filter((pl.col.v-pl.col.v0).is_between(2,6)).height)
v = pl.concat(d).sort("rok", pl.col.KODZASTUP.cast(pl.Int64), "OSTRANA", pl.col.PORCISLO.cast(pl.Int64)).to_dicts()
s = [dict(n=i+1, **x) for i, x in enumerate(random.Random(SEMINKO).sample(v, 100))]
f = KOREN/"data/vzorek_100_starostu.json"
if f.exists(): assert json.loads(f.read_text()) == s; print("souhlasí s uloženým")
else: f.write_text(json.dumps(s, ensure_ascii=False, indent=1))
print(len(v))
for x in s: print(x["n"], x["rok"], x["NAZEVZAST"], "|", x["JMENO"], x["PRIJMENI"], x["VEK"], "|", x["POVOLANI"], "|", x["BYDLISTEN"])
