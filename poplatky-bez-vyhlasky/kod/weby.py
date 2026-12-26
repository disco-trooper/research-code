# /// script
# dependencies = ["protego", "lxml"]
# ///
"""Projde weby kandidátů a uloží stránky, kde může být sazba nebo výzva pro rok 2025.

nice -n 15 uv run poplatky-obci/kod/weby.py
Nejdřív robots.txt. Zákaz pro všechny nebo pro roboty Claude/Anthropic = web se nečte.
Jeden proud, pauza aspoň 1 s (nebo Crawl-delay), nejvýš 25 stránek na obec.
"""
import html
import io
import json
import re
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.parse as up
import urllib.request
import zipfile
from pathlib import Path

from lxml import html as lh
from protego import Protego

D = Path(__file__).parent.parent / "data"
UA = "vyzkum-poplatky/1.0 (jednorazova studie verejnych dat)"
ROBOTI = (UA, "ClaudeBot", "Claude-User", "Claude-SearchBot", "Claude-Web", "anthropic-ai")
MAX = 25
VAHY = [(r"poplat", 10), (r"\bps[ůiy]\b|\bpsu\b|psi\b", 6), (r"odpad|popeln|svoz", 5), (r"cen[ií]k|sazb", 5), (r"vyhl[aá][sš]", 4),
        (r"2025", 4), (r"zpravodaj|obcasnik|občasník|noviny", 4), (r"[uú][rř]edn[ií].?deska", 3), (r"aktualit|ozn[aá]men|archiv", 3),
        (r"povinn|dokument|formul", 1), (r"2026|202[0-3]|201\d", -4), (r"gdpr|cookie|fotogal|kalend|mapa|kontakt|login|rss", -8)]


def get(url, limit=6_000_000):
    u = up.quote(up.unquote(url), safe="/:?&=%#;,+@!~*'()[]")
    r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=30, context=ssl.create_default_context())
    return r.geturl(), r.headers.get_content_type(), r.read(limit), r.headers.get_content_charset()


def na_text(typ, url, b, zn):
    if b[:4] == b"%PDF":
        return subprocess.run(["pdftotext", "-layout", "-", "-"], input=b, capture_output=True).stdout.decode("utf8", "replace")
    if b[:2] == b"PK":
        try:
            with zipfile.ZipFile(io.BytesIO(b)) as z:
                x = b" ".join(z.read(n) for n in z.namelist() if n in ("word/document.xml", "content.xml"))
            return html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"</(w:p|text:p)>", "\n", x.decode("utf8", "replace"))))
        except zipfile.BadZipFile:
            return ""
    if "html" in typ or "text" in typ:
        t = b.decode(zn or "utf8", "replace")
        t = re.sub(r"(?s)<(script|style)[^>]*>.*?</\1>", " ", t)
        return re.sub(r"[ \t]*\n\s*", "\n", html.unescape(re.sub(r"<[^>]+>", "\n", t)))
    return ""


def vaha(s, t):
    s = s.lower()
    w = sum(v for r, v in VAHY if re.search(r, s))
    return w + (4 if t == "psi" and re.search(r"\bps[ůiy]\b|psu\b", s) else 0)


def obec(k, t, host, jen=None):
    """jen = adresy z vyhledávače; pak se nečtou odkazy, jen těchto nejvýš 8 stránek."""
    adr = D / "weby" / k
    adr.mkdir(parents=True, exist_ok=True)
    out = {"host": host, "stranky": []}
    schema, host = host.split("://") if "://" in host else ("https", host)
    try:
        _, typ, b, _ = get(f"{schema}://{host}/robots.txt", 200_000)
        rob = Protego.parse("" if "html" in typ else b.decode("utf8", "replace"))
        out["robots"] = "zadny" if "html" in typ else "ok"
    except urllib.error.HTTPError as e:
        rob = Protego.parse("")
        out["robots"] = f"HTTP {e.code}"
        if e.code in (401, 403, 429) or e.code >= 500:
            out["stav"] = "nedostupny"
            return out
    except Exception as e:
        out.update(robots="chyba", stav=f"nedostupny: {type(e).__name__} {e}"[:120])
        return out
    if not all(rob.can_fetch(f"{schema}://{host}/", r) for r in ROBOTI):
        out["stav"] = "zakaz robots.txt"
        return out
    pauza = max([1.1] + [float(rob.crawl_delay(r) or 0) for r in ROBOTI[:3]])
    limit = MAX if pauza <= 10 else 10
    fronta, videno, n = {f"{schema}://{host}/": 99}, set(), 0
    if jen is not None:
        fronta, limit = {u: 99 for u in jen}, 8
    while fronta and n < limit:
        url = max(fronta, key=fronta.get)
        w = fronta.pop(url)
        if url in videno or w < 1:
            continue
        videno.add(url)
        if not all(rob.can_fetch(url, r) for r in ROBOTI):
            out["zakazane_cesty"] = out.get("zakazane_cesty", 0) + 1
            continue
        time.sleep(pauza)
        n += 1
        try:
            konec, typ, b, zn = get(url)
        except Exception as e:
            out["stranky"].append({"url": url, "chyba": f"{type(e).__name__} {e}"[:100]})
            continue
        tx = na_text(typ, konec, b, zn)
        (adr / f"{'h' if jen is not None else ''}{n:02d}.txt").write_text(f"{konec}\n{tx}")
        out["stranky"].append({"url": konec, "typ": typ, "znaku": len(tx.strip())})
        if "html" in typ and jen is None:
            try:
                dom = lh.fromstring(b)
            except Exception:
                continue
            for a in dom.iter("a"):
                h = a.get("href") or ""
                if h.startswith(("mailto:", "tel:", "javascript:", "#")):
                    continue
                try:
                    cil = up.urldefrag(up.urljoin(konec, h.strip()))[0]
                    p = up.urlsplit(cil)
                except ValueError:
                    continue
                if p.scheme not in ("http", "https") or p.netloc.removeprefix("www.") != up.urlsplit(konec).netloc.removeprefix("www."):
                    continue
                popis = f"{a.text_content()} {a.get('title') or ''} {up.unquote(p.path)} {p.query}"
                if re.search(r"podm[ií]nky (u[zž]it|pou[zž])|autorsk", popis.lower()):
                    out.setdefault("podminky", []).append(cil)
                if cil not in videno and not re.search(r"\.(jpe?g|png|gif|mp4|zip|ics|xls)$", p.path.lower()):
                    fronta[cil] = max(fronta.get(cil, -99), vaha(popis, t))
    out["stav"] = "precteno"
    return out


if __name__ == "__main__":
    hosty = json.load(open(D / "hosty.json"))
    vyber = {o["k"]: o for o in json.load(open(D / "vyber.json"))}
    f = D / "weby.json"
    vysl = json.load(open(f)) if f.exists() else {}
    if sys.argv[1:] == ["--hledani"]:  # druhý průchod: co našel vyhledávač na webu obce
        for k, adresy in json.load(open(D / "adresy.json")).items():
            r = obec(k, vyber[k]["poplatek"], hosty[k], adresy)
            vysl[k]["hledani"] = r
            f.write_text(json.dumps(vysl, ensure_ascii=False, indent=1))
            print(k, r["stav"], len(r["stranky"]), r.get("zakazane_cesty", 0), flush=True)
        sys.exit()
    for k in sys.argv[1:] or hosty:
        if k in vysl and not sys.argv[1:]:
            continue
        vysl[k] = obec(k, vyber[k]["poplatek"], hosty[k])
        ico = vyber[k]["ico"]
        texty = " ".join(p.read_text() for p in (D / "weby" / k).glob("*.txt"))
        cista = re.sub(r"\s", "", texty)
        vysl[k]["ico_na_webu"] = ico in cista or ico.lstrip("0") in cista
        f.write_text(json.dumps(vysl, ensure_ascii=False, indent=1))
        print(k, vysl[k]["robots"], vysl[k]["stav"], len(vysl[k]["stranky"]), "ičo" if vysl[k]["ico_na_webu"] else "BEZ IČO",
              vysl[k].get("podminky", "")[:2], flush=True)
