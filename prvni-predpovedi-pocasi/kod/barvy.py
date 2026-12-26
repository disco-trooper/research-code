"""Které předpovědi mají směr změněný barevným inkoustem. Tři nezávislé signály: hlášení přepisů A a B, zvláštní čtení a počet barevných bodů.
  barvy.py <složka výřezů> <výstup>            zvláštní čtení (Claude Fable 5.2), každý výřez v nové konverzaci
Výstup na výřez: {"corrections":[{district,column,ink,original,corrected}], "bodu": podíl barevných bodů mimo patu listu}"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
from prepis2 import KONEC, dotaz
Z = '''The image is the forecast part of a Victorian weather sheet, written in black or brown-black ink. Some words were later struck out, overwritten or added in COLOURED ink (red, orange or bright blue). List every place where coloured ink touches a WIND DIRECTION (letters N, S, E, W, or words between them such as "to", "and", "back"), including letters gone over in colour. Ignore coloured ink that only touches force or weather words, and the initials at the foot. Do not list black corrections. Return {"corrections":[{"district":"printed district name","column":"left|right","ink":"red|blue","original":"wind direction before the coloured ink, [?] for letters that cannot be recovered","corrected":"wind direction after it"}]}; an empty list if there is none. '''


def bodu(f):
    """Podíl výrazně červených a sytě modrých bodů. Papír je světle modrý, proto se měří odchylka od místního pozadí."""
    im = Image.open(f).convert("RGB"); im = im.crop((int(.04 * im.width), 0, int(.97 * im.width), int(.72 * im.height))); a = np.asarray(im, float); p = np.median(a, (0, 1))
    r, g, b = (a / p).transpose(2, 0, 1); return dict(cervena=float(((r - g > .22) & (r - b > .22)).mean()), modra=float(((b - r > .28) & (r < .6)).mean()))


if __name__ == "__main__":
    V, O = Path(sys.argv[1]).resolve(), Path(sys.argv[2]); O.mkdir(parents=True, exist_ok=True)
    for f in sorted(V.glob("p*.png")):
        o = O / f"{f.stem}.json"
        if o.exists(): continue
        j = dotaz(f, Z + KONEC, "anthropic/claude-fable-5-2"); j["bodu"] = bodu(f); o.write_text(json.dumps(j, ensure_ascii=False, indent=1)); print(f.stem, j["_s"], len(j["corrections"]), flush=True)
