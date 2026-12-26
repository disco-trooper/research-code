"""Úplnost vylosovaných čísel podle zastupitelstva (bez vazby na kandidáty): duplicity a mezery v řadě."""
import json
from starosta import *
out = {}
for r in ROKY:
    z = radne(zastupitelstva(r), r); s = strany_s_cislem(r)
    if "DATUMVOLEB" in s.columns: s = radne(s, r)
    vl = z.filter(pl.col.REGURAD == pl.col.KODZASTUP)["KODZASTUP"].unique().to_list()
    g = (s.with_columns(p=pl.col.POR_STR_HL.cast(pl.Int32)).group_by("KODZASTUP","COBVODU")
         .agg(k=pl.len(), ru=pl.col.p.n_unique(), mx=pl.col.p.max(), mn=pl.col.p.min()))
    f = lambda d: dict(zastupitelstev_obvodu=d.height, duplicity=d.filter(pl.col.ru < pl.col.k).height, mezery=d.filter(pl.col.mx > pl.col.k).height, nekladne=d.filter(pl.col.mn < 1).height)
    out[r] = dict(vse=f(g), vlastni_urad=f(g.filter(pl.col.KODZASTUP.is_in(vl)))); print(r, out[r])
(KOREN/"vysledky/uplnost.json").write_text(json.dumps(out, indent=1))
