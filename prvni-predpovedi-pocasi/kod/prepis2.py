"""Přepis pro druhý pokus. Hotové soubory přeskočí, takže jde navázat stejným příkazem.
  prepis2.py <složka výřezů> <složka výstupu> <A|jméno modelu Gemini> [výřez,výřez…]
A = Claude Opus 5.6 přes omp; Gemini přes agy, vždy nová konverzace v prázdné složce jen s jedním obrázkem."""
import json, re, shutil, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from vitr import kraj
SPOL = "You transcribe Victorian handwritten weather sheets. Copy exactly what is written; never infer from meteorology or from neighbouring rows. Write [?] for anything you cannot read. Struck-out words are omitted; words inserted above the line are included. Corrections in red ink count as the final text: give the corrected reading. "
M = SPOL + '''The image is the table of station observations. Columns differ between sheets. Older sheets: D = wind direction, F = force. Later: W = wind direction, F = force, X or Ex = extreme force since last report, Q or D = direction of extreme force (may be a number). Latest: Wind, Force, Extreme Force, Extreme Direction. A single letter Z (it can look like Y) means calm. A handwritten station name next to a struck-out printed one replaces it. Return {"columns":[headings as printed],"rows":[{"station":"","dir":"","force":"","xforce":"","xdir":""}]}, one row per printed or handwritten station, in order, "" when the cell is blank or absent, "-" when a dash is written. '''
P = SPOL + '''The image is the forecast part of the sheet: districts, usually with a left and a right column for two periods. The left edge may be hidden in the binding. Where letters of a wind direction (N, S, E, W) are hidden there, or a wind direction before "to" is missing, write [?] in that place and never guess it. If you can see that nothing of the wind direction is missing, do not write [?]. A partly visible letter that can be identified counts as visible. Pen strokes in the margin left of the text belong to the opposite page and are not letters. Other cut words that are obvious (places, strong, variable, as) are written in full. Return {"heading":"all printed and handwritten heading words that are not struck out","left_heading":"","right_heading":"","red_corrections":["district and column where red ink changes the wind direction"],"rows":[{"district":"","left":"full text","right":"full text"}]}. Keep "as next above", "similar", "do.", "& back", "in places" literally. Give wind directions in plain capitals without raised letters. If there is only one column, put it in "left" and leave "right" empty. Do not return the printed explanations. '''
# Gemini čte každý sloupec zvlášť a zvětšený: v celém výřezu slévalo ozdobné tahy (SSW × SW)
PUL = P[:P.index("The image is the forecast part")] + '''The image is ONE column of the forecast part of the sheet: handwritten texts beside printed district names (the names stand right of the texts in the left column, left of them in the right column). STRANA Letter shapes: S is a tall flourish that often runs into the next letter, so SSW shows two such strokes and SW only one; E looks like a Greek epsilon or a 2; N has a long first stroke. Before answering, count the letters of every wind direction stroke by stroke. Return {"heading":"heading words of this column that are not struck out","red_corrections":["districts where red ink changes the wind direction"],"rows":[{"district":"","text":"full text"}]}, one row per printed district, top to bottom. Keep "as next above", "similar", "do.", "& back", "in places" literally. Give wind directions in plain capitals. Ignore scraps of the other column, station figures and the printed explanations. '''
LEVA = "The left edge may be hidden in the binding. Where letters of a wind direction are hidden there, or a wind direction before 'to' is missing, write [?] in that place and never guess it; if nothing of the wind direction is missing, do not write [?]. A partly visible letter that can be identified counts as visible. Pen strokes in the margin left of the text belong to the opposite page and are not letters. Other cut words that are obvious are written in full. Dark curls and loops at the extreme left, on or beside the fold, are ends of lines on the opposite page: never read them as E or S. When a line begins with 'to N and W', the first direction is hidden: write '[?] to N and W'. A direction is read from the letters on the line itself: SE stays SE even if a curl stands before it."
KONEC = "Answer with one JSON object and nothing else."


def claude(f, zadani, model="anthropic/claude-opus-5-6"):
    r = subprocess.run(["omp", "-p", "--no-session", "--no-tools", "--no-skills", "--model", model, "--thinking", "medium",
                        "--system-prompt", "You are a careful palaeographer.", f"@{f}", zadani], capture_output=True, text=True, cwd="/tmp", stdin=subprocess.DEVNULL)
    return r.stdout, r.stderr


def gemini(f, zadani, model):
    d = Path("/tmp/gx") / f"{f.stem}-{time.time_ns()}"; d.mkdir(parents=True); shutil.copy(f, d / "image.png")
    try:
        r = subprocess.run(["agy", "-p", "Look at @image.png only. Use no other file, no code, no web. " + zadani, "--model", model, "--add-dir", str(d),
                            "--output-format", "stream-json", "--print-timeout", "280s"], capture_output=True, text=True, cwd=d, stdin=subprocess.DEVNULL, timeout=320)
    except subprocess.TimeoutExpired: return "", "čas vypršel"
    finally: shutil.rmtree(d, ignore_errors=True)
    L = [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]
    nastroje = [(s["step_update"].get("tool_name"), json.dumps(s["step_update"].get("tool_info", {}).get("parameters", {}))) for s in L if s.get("event") == "step_update" and s["step_update"].get("step_type") == "tool"]
    cizi = [n for n in nastroje if str(d) not in n[1]]
    if cizi: return "", f"sáhl jinam: {cizi[:2]}"
    k = [s["result"] for s in L if s.get("event") == "result"]
    return (k[-1].get("response") or "", str(k[-1].get("status")) + str(k[-1].get("error", ""))) if k else ("", r.stderr[-300:] + r.stdout[-200:])


def po_sloupcich(f, kdo):
    """Dva dotazy na zvětšené sloupce, výsledek ve tvaru celého výřezu."""
    from PIL import Image
    d = f.parent / "sloupce"; d.mkdir(exist_ok=True); im = Image.open(f).convert("RGB"); w, h = im.size; v = []; s = 0
    for jm, x0, x1 in (("left", 0, .58), ("right", .36, 1)):
        g = d / f"{f.stem}_{jm}.png"
        if not g.exists(): c = im.crop((int(x0 * w), 0, int(x1 * w), int(.86 * h))); c.resize((c.width * 2, c.height * 2), Image.LANCZOS).save(g)
        v.append(dotaz(g, PUL.replace("STRANA", LEVA if jm == "left" else "") + KONEC, kdo)); s += v[-1]["_s"]
    def kl(r):
        s = re.sub("[^a-z]", "", r["district"].lower())
        try: return "francie" if "france" in s else kraj(r["district"])
        except ValueError: return s      # zbytek textu místo jména kraje; ohlásí ho až sestav.py
    L, R = ({kl(r): r for r in x["rows"]} for x in v)
    jmena = list(L) + [k for k in R if k not in L]
    return dict(sloupce=v, left_heading=v[0].get("heading", ""), right_heading=v[1].get("heading", ""), red_corrections=[x.get("red_corrections") for x in v],
                rows=[dict(district=(L.get(k) or R[k])["district"], left=L.get(k, {}).get("text", ""), right=R.get(k, {}).get("text", "")) for k in jmena], _s=s)


def dotaz(f, zadani, kdo):
    """Vrátí rozebraný JSON; nejvýš tři pokusy."""
    for _ in range(3):
        t = time.time(); o, e = claude(f, zadani) if kdo == "A" else claude(f, zadani, kdo) if "/" in kdo else gemini(f, zadani, kdo)
        g = re.search(r"\{.*\}", o, re.S)
        try: j = json.loads(g.group(0)); j["_s"] = round(time.time() - t); return j
        except Exception: print(f.stem, kdo, "chyba", o[-150:], e[-300:], flush=True); time.sleep(15)
    sys.exit("třikrát chyba")


if __name__ == "__main__":
    vyr, vys, kdo = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3]; vys.mkdir(parents=True, exist_ok=True)
    cele = set(json.loads((vyr / "cele.json").read_text()))      # listy se jmény krajů vlevo: sloupce nejde číst zvlášť
    jen = set(sys.argv[4].split(",")) if len(sys.argv) > 4 else None
    for f in sorted(vyr.glob("*.png")):
        out = vys / f"{f.stem}.json"
        if out.exists() or jen and f.stem not in jen: continue
        j = po_sloupcich(f, kdo) if f.stem[0] == "p" and kdo.startswith("gemini") and f.stem not in cele else dotaz(f, (M if f.stem[0] == "m" else P) + KONEC, kdo); out.write_text(json.dumps(j, ensure_ascii=False, indent=1)); print(f.stem, kdo, j["_s"], "s", flush=True)
