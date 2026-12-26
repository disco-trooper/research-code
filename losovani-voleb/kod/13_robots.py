"""Které weby z padesátky zakazují automatické čtení v robots.txt (obecné pravidlo pro User-agent: *)."""
import json, urllib.robotparser as rp
import requests
from spolecne import KOREN
o = {}
for l in open(KOREN/"data/domeny.tsv"):
    n, d, m = l.rstrip("\n").split("\t")
    for h in ("www."+d, d):
        try: r = requests.get(f"https://{h}/robots.txt", timeout=20, headers={"User-Agent":"Mozilla/5.0 (compatible; soukromy-vyzkum-voleb/1.0)"})
        except Exception as e: s = "nedostupné"; continue
        t = r.text.lstrip("\ufeff")
        if r.status_code != 200 or "<html" in t[:300].lower(): s = "bez robots.txt"; break
        p = rp.RobotFileParser(); p.parse(t.splitlines())
        s = "povoleno" if p.can_fetch("soukromy-vyzkum", f"https://{h}/volby") else "ZAKÁZÁNO"; break
    o[n] = dict(mesto=m, web=d, robots=s)
    if s != "povoleno": print(n, m, d, s)
(KOREN/"data/robots.json").write_text(json.dumps(o, ensure_ascii=False, indent=1))
