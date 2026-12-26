"""Šetrné procházení webů 50 měst: stránky o volbách a dokumenty o losování/registraci. 1 dotaz/s na web, nejvýš 70 stránek."""
import json, re, sys, time, heapq, hashlib
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlparse, urldefrag
import requests
from bs4 import BeautifulSoup
from spolecne import KOREN
OUT = KOREN/"data/weby"; OUT.mkdir(exist_ok=True)
VAHY = [(r"losov|vylosov",12),(r"kandid[aá]tn|kandidátk|kandidatk",7),(r"registra[cč]n|registrac|registrov",5),(r"volb|voleb",5),(r"zastupitelstev|zastupitelstva-obc",3),(r"2026|2022",3),(r"komun[aá]ln",3),(r"[uú][rř]edn[ií].{0,3}desk|archiv",1)]
ZLE = r"prezident|poslanec|evropsk|snemovn|sněmovn|kraj(e|ů|sk)|2025|2024|2023|2021|2020|usnesen|výbor|jpg|png|vzor|okrskov"
ZAKAZ = r"mailto|facebook|javascript|login|kadate|css=|[?&]mo=|xpr=1|zmena-vzhledu|mapa-webu|calendar|authcookie|rssguide|\?lang"
def skore(t):
    t = t.lower(); s = sum(v for r, v in VAHY if re.search(r, t)); return s - 6*len(re.findall(ZLE, t))/ (1 if s < 12 else 2)
def projdi(n, domena, mesto, extra=()):
    f = OUT/f"{n}.json"
    if f.exists(): return n, None
    s = requests.Session(); s.headers["User-Agent"] = "Mozilla/5.0 (compatible; soukromy-vyzkum-voleb/1.0)"
    fronta, videno, stranky, doky = [], set(), [], []
    def pridej(u, sc, text, odkud):
        u = urldefrag(u)[0]
        if u in videno or not u.startswith("http"): return
        videno.add(u); heapq.heappush(fronta, (-sc, len(videno), u, text, odkud))
    for u in (f"https://www.{domena}/", f"https://{domena}/", f"https://www.{domena}/volby"): pridej(u, 6, "start", "")
    for r in (2026, 2022):
        for t in "ab":
            p = KOREN/f"data/hledani/{n}_{r}_{t}.json"
            if p.exists():
                x = p.read_text(); x = json.loads(x[:x.rfind("}")+1])["results"]
                for h in x:
                    if domena.split(".")[-2] in urlparse(h["url"]).netloc or "mesta.obce.cz" in h["url"]: pridej(h["url"], 1+skore(h["title"]+" "+h["url"]), h["title"], "hledani")
    for u in extra: pridej(u, 20, "rucne", "")
    povol = {domena.split(".")[-2]} ; chyby = 0
    while fronta and len(stranky)+len(doky) < 70 and chyby < 12:
        sc, _, u, text, odkud = heapq.heappop(fronta)
        if -sc < 4 and len(stranky) > 5: break
        try: r = s.get(u, timeout=25)
        except Exception as e: chyby += 1; continue
        time.sleep(1)
        if r.status_code != 200: chyby += 0.5; continue
        ct = r.headers.get("content-type", "").lower()
        if "html" in ct:
            b = BeautifulSoup(r.content, "lxml"); tit = (b.title.get_text(strip=True) if b.title else "")
            povol.add(urlparse(r.url).netloc.replace("www.",""))
            for x in b(["script","style"]): x.decompose()
            tx = b.get_text(" ", strip=True); stranky.append(dict(url=r.url, titul=tit, odkaz=text, skore=-sc, text=tx[:20000] if re.search("losov|kandidátní list|podán", tx) else ""))
            for a in b.find_all("a", href=True):
                h = urljoin(r.url, a["href"]); t = a.get_text(" ", strip=True)[:200] + " " + (a.get("title") or "")
                host = urlparse(h).netloc
                if not (any(p in host for p in povol) or "obce.cz" in host): continue
                sk = skore(t + " " + h)
                if re.search(r"volb|voleb", (tit + r.url).lower()): sk += 2
                if re.search(ZAKAZ, h.lower()): continue
                if re.search(r"rozhodnut|losov|podan.{0,3} kandid|registrac", (tit+" "+text).lower()) and re.search(r"\.pdf|\.docx?|/file|download|assets|priloh", h.lower()): sk = max(sk, 9)
                if sk >= 4: pridej(h, sk, t, r.url)
        else:
            jm = f"{n}_{hashlib.md5(u.encode()).hexdigest()[:8]}"; p = OUT/"dok"; p.mkdir(exist_ok=True)
            pr = ".pdf" if r.content[:4]==b"%PDF" else (".docx" if r.content[:2]==b"PK" else (".doc" if r.content[:4]==b"\xd0\xcf\x11\xe0" else ".bin"))
            (p/(jm+pr)).write_bytes(r.content); doky.append(dict(url=u, text=text, odkud=odkud, soubor=jm+pr))
    f.write_text(json.dumps(dict(n=n, mesto=mesto, domena=domena, stranky=stranky, dokumenty=doky, zbylo=[(-a, c, d) for a,_,c,d,_ in sorted(fronta)[:25]]), ensure_ascii=False, indent=1))
    return n, (len(stranky), len(doky))
if __name__ == "__main__":
    r = [l.rstrip("\n").split("\t") for l in open(KOREN/"data/domeny.tsv")]
    od, do = int(sys.argv[1]), int(sys.argv[2])
    ex = json.loads((KOREN/"data/extra_odkazy.json").read_text()) if (KOREN/"data/extra_odkazy.json").exists() else {}
    with ThreadPoolExecutor(8) as e:
        for v in e.map(lambda x: projdi(int(x[0]), x[1], x[2], ex.get(x[0], ())), [x for x in r if od <= int(x[0]) <= do]): print(v, flush=True)
