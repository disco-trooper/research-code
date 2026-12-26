"""Rozřízne listy na měření a předpověď, odstraní datum, přidělí náhodná čísla. Klíč zůstává v data/klic.json."""
import json, random
from pathlib import Path
from PIL import Image
D = Path(__file__).resolve().parent.parent / "data"
# podíl výšky, kde začíná předpověď; None = list předpověď nemá
REZ = {"1861_09_11": .765, "1861_09_23": .755, "1861_10_09": .75, "1861_10_20": .625, "1862_06_13": .685, "1862_06_23": .76,
       "1862_11_08": .68, "1862_11_15": .68, "1863_02_10": .615, "1863_02_23": .60, "1863_05_11": .59, "1863_05_20": .59,
       "1864_11_13": None, "1864_11_20": None, "1864_12_04": None, "1864_12_22": .61, "1865_04_03": .61, "1865_04_20": .61,
       "1866_05_04": .625, "1866_05_37": .62}
r = random.Random(7); O = D / "vyrezy"; O.mkdir(exist_ok=True); klic = {}
cisla = r.sample(range(100, 1000), 40)
for i, (l, z) in enumerate(REZ.items()):
    im = Image.open(D / "listy" / f"{l}.png").convert("RGB"); w, h = im.size
    m = f"m{cisla[2*i]}"; im.crop((0, int(.05 * h), w, int((z or .68) * h))).save(O / f"{m}.png"); klic[m] = l
    if z:
        p = f"p{cisla[2*i+1]}"; im.crop((0, int((z - .008) * h), w, h)).save(O / f"{p}.png"); klic[p] = l
(D / "klic.json").write_text(json.dumps(klic, indent=1))
