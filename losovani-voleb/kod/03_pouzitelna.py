"""Počet použitelných losování. Nikdy nenačítá POR_STR_HL."""
import json
from starosta import *
def pripady(rok, vse=False):
    z = zastupitelstva(rok)
    if not vse: z = radne(z, rok)
    klic = ["KODZASTUP"] + (["DATUMVOLEB"] if "DATUMVOLEB" in z.columns else [])
    # řádek OBVODY=1/0 = celé zastupitelstvo; víc obvodů = jedno losování
    zz = z.filter(pl.col.STAV_OBCE == "0").unique(klic)
    vl = zz.filter(pl.col.REGURAD == pl.col.KODZASTUP)
    k = oznac(kandidati(rok), z).join(vl.select(klic), on=klic, how="semi")
    s = strany(rok).join(vl.select(klic), on=klic, how="semi")
    kk = s.group_by(klic).agg(k=pl.col.OSTRANA.n_unique())
    st = k.filter(pl.col.starosta).group_by(klic).agg(kand=pl.len(), n_list=pl.col.OSTRANA.n_unique(), OSTRANA=pl.col.OSTRANA.first())
    d = vl.select(*klic, "NAZEVZAST", "DRUHZASTUP").join(kk, on=klic).join(st, on=klic, how="left").with_columns(rok=pl.lit(rok))
    return d, dict(rok=rok, vlastni_urad=vl.height, alespon2=d.filter(pl.col.k>=2).height,
      zadny=d.filter((pl.col.k>=2)&pl.col.n_list.is_null()).height, vice=d.filter((pl.col.k>=2)&(pl.col.n_list>1)).height,
      pouzitelna=d.filter((pl.col.k>=2)&(pl.col.n_list==1)).height)
if __name__ == "__main__":
    vys, casti = {}, []
    for vse in (False, True):
        rr = []
        for r in ROKY:
            d, s = pripady(r, vse); rr.append(s); print(s)
            if not vse: casti.append(d.filter((pl.col.k>=2)&(pl.col.n_list==1)))
        t = sum(x["pouzitelna"] for x in rr); vys["vcetne_mimoradnych" if vse else "radne"] = dict(roky=rr, celkem=t); print("celkem", t)
    u = pl.concat([c.select("rok","KODZASTUP","NAZEVZAST","DRUHZASTUP","k","kand","OSTRANA") for c in casti]).sort("rok", pl.col.KODZASTUP.cast(pl.Int64))
    u = u.filter(~pl.col.NAZEVZAST.is_in(json.loads((KOREN / "data/zname_obce.json").read_text()) if (KOREN / "data/zname_obce.json").exists() else [])); vys["radne"]["bez_znamych"] = u.height
    print("bez známých", u.height, "součet 1/k", round(float((1/u["k"]).sum()),1))
    vys["radne"]["ocekavani_nahody"] = float((1/u["k"]).sum()); vys["radne"]["k_rozdeleni"] = dict(sorted(u["k"].value_counts().rows()))
    print(vys["radne"]["k_rozdeleni"], u["kand"].value_counts().rows())
    u.write_csv(KOREN/"data/pouzitelna_losovani.csv")  # bez vylosovaných čísel
    (KOREN/"vysledky/pouzitelna.json").write_text(json.dumps(vys, ensure_ascii=False, indent=1))
