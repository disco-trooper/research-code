"""Dva obrázky na list pro druhého čtenáře: levý (a) a pravý (b) sloupec textu. Jména souborů jsou losová čísla, nahoře datum a jméno zítřka."""
import csv, datetime as dt, pathlib
from PIL import Image, ImageDraw, ImageFont
from vyrez import nacti
Z = pathlib.Path(__file__).resolve().parent.parent; C = Z / "data/cteni2/listy"; C.mkdir(parents=True, exist_ok=True)
pis = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 26)
for r in csv.DictReader(open(Z / "losovani.csv")):
    d = r["den"].replace("-", "")
    if (C / f"{r['id']}b.jpg").exists(): continue
    f = Z / f"data/listy/{d}.djvu"
    if not f.exists(): print("chybí", r["id"], r["den"]); continue
    im = nacti(f); W, H = im.size          # až k dolnímu okraji: na pár listech text přetéká pod rámeček
    a, b = im.crop((int(.010*W), int(.565*H), int(.262*W), H)), im.crop((int(.232*W), int(.50*H), int(.462*W), H))
    e = dt.date.fromisoformat(r["den"]); w = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
    for s, k in (("a", a), ("b", b)):          # sloupce zvlášť: vedle sebe by je model při zmenšení nepřečetl
        k = k.resize((1100, int(k.height * 1100 / k.width)), Image.LANCZOS); im = Image.new("RGB", (1100, k.height + 36), "white"); im.paste(k, (0, 36))
        ImageDraw.Draw(im).text((10, 4), f"{r['id']}{s}   {w[e.weekday()]} {r['den']}   tomorrow = {w[(e.weekday()+1)%7]}", fill="blue", font=pis)
        im.save(C / f"{r['id']}{s}.jpg", quality=80)
