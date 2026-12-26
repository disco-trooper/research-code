"""Přepis výřezů dvěma modely, jeden po druhém. Hotové soubory přeskočí, takže jde navázat stejným příkazem."""
import json, re, subprocess, sys, time
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data"
MODELY = {"A": "anthropic/claude-opus-5-6", "B": "openai-codex/gpt-6-luna"}
SPOL = "You transcribe Victorian handwritten weather sheets. Copy exactly what is written; never infer from meteorology or from neighbouring rows. Write [?] for anything you cannot read. Struck-out words are omitted; words inserted above the line are included. Answer with one JSON object and nothing else. "
M = SPOL + '''The image is the table of station observations. Columns differ between sheets. Older sheets: D = wind direction, F = force. Later: W = wind direction, F = force, X = extreme force since last report, Q = direction of extreme force (may be a number). Latest: Wind, Force, Extreme Force, Extreme Direction. Return {"columns":[headings as printed],"rows":[{"station":"","dir":"","force":"","xforce":"","xdir":""}]}, one row per printed or handwritten station, in order, "" when the cell is blank or absent, "-" when a dash is written.'''
P = SPOL + '''The image is the forecast part of the sheet: districts, usually with a left and a right column for two periods. Return {"heading":"all printed and handwritten heading words that are not struck out","left_heading":"","right_heading":"","rows":[{"district":"","left":"full text","right":"full text"}]}. Keep "as next above", "similar", "do.", "& back", "in places" literally. If there is only one column, put it in "left" and leave "right" empty. Do not return the printed explanations.'''
if "--dodatek" in sys.argv: MODELY = {"C": "anthropic/claude-sonnet-5-6"}   # dodatečný přepis, verdikt nemění
for f in sorted((D / "vyrezy").glob("*.png")):
    for k, model in MODELY.items():
        out = D / "prepisy" / k / f"{f.stem}.json"; out.parent.mkdir(parents=True, exist_ok=True)
        if out.exists(): continue
        for pokus in range(3):
            t = time.time()
            r = subprocess.run(["omp", "-p", "--no-session", "--no-tools", "--no-skills", "--model", model, "--thinking", "medium",
                                "--system-prompt", "You are a careful palaeographer.", f"@{f}", M if f.stem[0] == "m" else P],
                               capture_output=True, text=True, cwd="/tmp", stdin=subprocess.DEVNULL)
            g = re.search(r"\{.*\}", r.stdout, re.S)
            try: j = json.loads(g.group(0))
            except Exception: print(f.stem, k, "chyba", r.stdout[-200:], r.stderr[-300:], flush=True); time.sleep(20); continue
            j["_s"] = round(time.time() - t); out.write_text(json.dumps(j, ensure_ascii=False, indent=1)); print(f.stem, k, j["_s"], "s", flush=True); break
        else: sys.exit("třikrát chyba")
