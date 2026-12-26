"""Stažení listů, výřezy a rozpoznání textu. Jeden proud stahování s pauzou 1 s, jeden pracovník na zpracování, nice 15.
Navazuje po přerušení. List DjVu i očištěný obrázek se po zpracování mažou, zůstává barevný výřez a text. S deštěm se nic nespojuje.
Odmítne-li server (403, 429), skončí a nic neobchází. Zastavení: vytvořit soubor data/plny/STOP."""
import csv, os, pathlib, subprocess, sys, threading, time, urllib.request, urllib.error, queue
os.nice(15)
from vyrez import nacti, cerna
Z = pathlib.Path(__file__).resolve().parent.parent; P = Z / "data/plny"; L, V = P / "listy", P / "vyrezy"
URL = "https://library.oarcloud.noaa.gov/"
def hotov(d): return all((V / f"{d}-{s}.{p}.txt").exists() for s in "ab" for p in ("vis", "barva"))
def zapis(t):
    with open(P / "prubeh.log", "a") as f: print(time.strftime("%F %T"), t, file=f)
def stahuj(ukoly, fronta, konec):
    for d, k, vel in ukoly:
        if (P / "STOP").exists() or konec.is_set(): break
        f = L / f"{d}.djvu"; stary = Z / f"data/listy/{d}.djvu"
        if not f.exists():
            if stary.exists() and stary.stat().st_size == vel: os.link(stary, f)
            else:
                for pokus in range(4):
                    t0 = time.time()
                    try:
                        b = urllib.request.urlopen(URL + k, timeout=120).read()
                        if len(b) == vel: (L / f"{d}.part").write_bytes(b); (L / f"{d}.part").rename(f); time.sleep(1); break
                        zapis(f"{d} jiná velikost {len(b)} místo {vel}")
                    except urllib.error.HTTPError as e:
                        if e.code in (403, 429): zapis(f"KONEC: server odmítl {e.code} u {d}"); konec.set(); break
                        zapis(f"{d} HTTP {e.code}")
                    except Exception as e: zapis(f"{d} {type(e).__name__}")
                    time.sleep(30 * (pokus + 1))
                else: zapis(f"NESTAŽENO {d}"); continue
        if f.exists(): fronta.put(d)
    fronta.put(None)
def zpracuj(davka):
    png = []
    for d in davka:
        try: im = nacti(L / f"{d}.djvu")
        except Exception as e: zapis(f"NEČITELNÝ SOUBOR {d} {type(e).__name__}"); continue
        W, H = im.size
        for s, (x0, y0, x1) in {"a": (.012, .575, .260), "b": (.232, .50, .462)}.items():      # až k dolnímu okraji listu
            v = im.crop((int(W*x0), int(H*y0), int(W*x1), H)); v.save(V / f"{d}-{s}.jpg", quality=80); cerna(v).save(V / f"{d}-{s}.png", compress_level=1); png += [V / f"{d}-{s}.png", V / f"{d}-{s}.jpg"]
    if png: subprocess.run([Z / "data/nastroje/vision", *png], check=True)
    for d in davka:
        if hotov(d):
            for s in "ab": (V / f"{d}-{s}.png").unlink(missing_ok=True)
            (L / f"{d}.djvu").unlink(missing_ok=True)
if __name__ == "__main__":
    L.mkdir(parents=True, exist_ok=True); V.mkdir(exist_ok=True)
    maxk = int(sys.argv[1]) if len(sys.argv) > 1 else 99
    ukoly = [(r["den"].replace("-", ""), r["soubor"], int(r["velikost"])) for r in csv.DictReader(open(Z / "poradi.csv")) if int(r["kolo"]) <= maxk]
    ukoly = [u for u in ukoly if not hotov(u[0])]; zapis(f"start, zbývá {len(ukoly)}")
    fronta, konec = queue.Queue(maxsize=150), threading.Event(); threading.Thread(target=stahuj, args=(ukoly, fronta, konec), daemon=True).start()
    n, t0, davka, bezi = 0, time.time(), [], True
    while bezi:
        x = fronta.get(); bezi = x is not None
        if bezi: davka.append(x)
        if len(davka) >= 20 or (not bezi and davka):
            zpracuj(davka); n += len(davka); davka = []; zapis(f"hotovo {n} z {len(ukoly)}, {(time.time()-t0)/n:.2f} s na list")
    zapis("konec")
