"""Zmenšený přehled listů; slouží jen k nalezení hranice mezi měřením a předpovědí."""
from pathlib import Path
from PIL import Image, ImageDraw
D = Path(__file__).resolve().parent.parent / "data"
fs = sorted((D / "listy").glob("*.png"))
W, H = 300, 500
for part in range(2):
    c = Image.new("RGB", (W * 5, (H + 14) * 2), "white"); d = ImageDraw.Draw(c)
    for i, f in enumerate(fs[part * 10:part * 10 + 10]):
        im = Image.open(f).convert("RGB").resize((W, H)); x, y = i % 5 * W, i // 5 * (H + 14)
        c.paste(im, (x, y + 14)); d.text((x, y), f.stem, fill="red")
        for k in range(1, 10): d.line((x, y + 14 + H * k // 10, x + 12, y + 14 + H * k // 10), fill="red", width=2)
    c.save(D / "nahled" / f"kontakt{part}.png")
