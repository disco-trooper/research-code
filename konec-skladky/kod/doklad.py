"""Stáhne jeden doklad po druhém: nejdřív robots.txt, pauza 2 s. Použití: doklad.py jméno URL [jméno URL ...]"""
import sys, time, pathlib, urllib.request, urllib.parse, urllib.robotparser, subprocess
D = pathlib.Path(__file__).parent.parent / "data/doklady"; UA = "vyzkum-dokumenty/1.0"
rp = {}
def smi(u):
    h = "/".join(u.split("/")[:3])
    if h not in rp:
        r = urllib.robotparser.RobotFileParser()
        try: t = urllib.request.urlopen(urllib.request.Request(h + "/robots.txt", headers={"User-Agent": UA}), timeout=30).read().decode("utf8", "ignore")
        except urllib.error.HTTPError as e: t = "" if e.code == 404 else "User-agent: *\nDisallow: /"
        except Exception: t = ""
        r.parse(t.splitlines()); rp[h] = r; time.sleep(1.5)
    return rp[h].can_fetch(UA, u)
a = sys.argv[1:]
for jm, u in zip(a[::2], a[1::2]):
    u = urllib.parse.quote(u, safe=":/?&=%()'")
    f = D / jm
    if not f.exists():
        if not smi(u): print("ZAKAZ/robots", jm, u); continue
        try: b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=120).read()
        except Exception as e: print("CHYBA", jm, e); time.sleep(2); continue
        d = f.with_suffix(".cast"); d.write_bytes(b); d.replace(f); time.sleep(2)
    if f.read_bytes()[:4] == b"%PDF": subprocess.run(["pdftotext", "-layout", f, f.with_suffix(".txt")])
    print("ok", jm, f.stat().st_size, flush=True)
