# /// script
# dependencies = ["protego", "lxml"]
# ///
"""Doplněk mimo plán: podoba obecních webů v roce 2025 z Internet Archive.

nice -n 15 uv run poplatky-obci/kod/archiv.py
Nejvýš 10 uložených stránek na obec, jeden proud, pauza 2 s. Obce se zákazem robots.txt se vynechají.
"""
import json
import re
import time
import urllib.parse as up
from pathlib import Path

from weby import D, get, na_text, vaha

CDX = "https://web.archive.org/cdx/search/cdx?"
hosty = json.load(open(D / "hosty.json"))
vyber = {o["k"]: o for o in json.load(open(D / "vyber.json"))}
weby = json.load(open(D / "weby.json"))
f = D / "archiv.json"
vysl = json.load(open(f)) if f.exists() else {}


def zkus(url):
    for i in range(4):
        time.sleep(2 + 15 * i)
        try:
            return get(url)
        except Exception as e:
            chyba = f"{type(e).__name__} {e}"[:120]
            if "404" in chyba or "403" in chyba:
                break
    return chyba


for k, h in hosty.items():
    if k in vysl or weby[k]["stav"].startswith("zakaz"):
        continue
    host = h.split("//")[-1].removeprefix("www.")
    q = {"url": host, "matchType": "domain", "from": "20241201", "to": "20251231", "output": "json", "filter": "statuscode:200",
         "collapse": "urlkey", "fl": "timestamp,original,mimetype", "limit": "4000"}
    r = zkus(CDX + up.urlencode(q))
    if isinstance(r, str):
        vysl[k] = {"chyba": r}
    else:
        radky = json.loads(r[2] or b"[]")[1:]
        t = vyber[k]["poplatek"]
        ohod = sorted(((vaha(up.unquote(u), t), ts, u) for ts, u, m in radky if re.search("html|pdf|word", m)), reverse=True)
        koren = [x for x in ohod if up.urlsplit(x[2]).path in ("", "/")][:1]
        vybr = koren + [x for x in ohod if x[0] > 0 and x not in koren][:9]
        adr = D / "archiv" / k
        adr.mkdir(parents=True, exist_ok=True)
        st = []
        for n, (_, ts, u) in enumerate(vybr, 1):
            s = zkus(f"https://web.archive.org/web/{ts}id_/{u}")
            if isinstance(s, str):
                st.append([ts, u, s])
                continue
            tx = na_text(s[1], s[0], s[2], s[3])
            (adr / f"{n:02d}.txt").write_text(f"{ts} {u}\n{tx}", errors="replace")
            st.append([ts, u, len(tx.strip())])
        vysl[k] = {"adres_v_archivu": len(radky), "stranky": st}
    f.write_text(json.dumps(vysl, ensure_ascii=False, indent=1))
    print(k, vysl[k].get("chyba") or (vysl[k]["adres_v_archivu"], len(vysl[k]["stranky"])), flush=True)
