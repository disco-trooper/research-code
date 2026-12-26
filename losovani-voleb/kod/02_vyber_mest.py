"""Pevný výběr 50 obcí s vlastním losováním (2022 i 2026). Běží před hledáním protokolů."""
import json, random, datetime
from spolecne import *
def vlastni(rok):
    z = zastupitelstva(rok).filter((pl.col.REGURAD == pl.col.KODZASTUP) & (pl.col.KODZASTUP == pl.col.OBEC) & (pl.col.STAV_OBCE == "0"))
    if "DATUMVOLEB" in z.columns: z = z.filter(pl.col.DATUMVOLEB == "20220923")
    pocet = strany(rok).group_by("KODZASTUP").agg(k=pl.col.OSTRANA.n_unique())
    return z.join(pocet, on="KODZASTUP").filter(pl.col.k >= 2).unique("KODZASTUP")
a, b = vlastni(2022), vlastni(2026)
spol = a.join(b.select("KODZASTUP", k26="k", urad26="REGURAD"), on="KODZASTUP")
znama = spol.filter(pl.col.NAZEVZAST.is_in(json.loads((KOREN / "data/zname_obce.json").read_text()) if (KOREN / "data/zname_obce.json").exists() else []))
pool = spol.join(znama, on="KODZASTUP", how="anti").sort(pl.col.KODZASTUP.cast(pl.Int64))
kody = pool["KODZASTUP"].to_list()
vyber = random.Random(SEMINKO).sample(kody, 50)
t = pool.select("KODZASTUP","NAZEVZAST","OKRES","POCOBYV",k22="k",k26="k26")
radky = [dict(poradi=i+1, **t.row(by_predicate=pl.col.KODZASTUP == c, named=True)) for i, c in enumerate(vyber)]
out = KOREN/"data/vyber_50_mest.json"
if out.exists():
    assert json.loads(out.read_text())["mesta"] == radky, "výběr se liší od uloženého"
    print("výběr souhlasí s uloženým")
else:
    out.write_text(json.dumps(dict(seminko=SEMINKO, ulozeno=datetime.datetime.now().isoformat(timespec="seconds"), pravidlo="REGURAD=KODZASTUP=OBEC, >=2 kandidátky v 2022 i 2026, řádné volby, bez dvou předem známých obcí", velikost_souboru=len(kody), vynechana_znama=znama["NAZEVZAST"].to_list(), mesta=radky), ensure_ascii=False, indent=1))
print(a.height, b.height, len(kody), znama["NAZEVZAST"].to_list())
for r in radky: print(r)
