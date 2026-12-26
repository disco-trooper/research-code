"""Z listu DjVu vyřízne text předpovědí (levý dolní rámeček a sloupec vedle něj) a odstraní barevný tisk mapy.
Mapa je modrá či zelená, teplotní čáry červené, text černý: největší ze tří barevných složek nechá tmavé jen černé."""
import subprocess, sys, pathlib, io
import numpy as np
from PIL import Image, ImageOps
Image.MAX_IMAGE_PIXELS = None
Z = pathlib.Path(__file__).resolve().parent.parent
DJ = Z / "data/nastroje/dj/bin/ddjvu"

def nacti(cesta):
    p = subprocess.run([DJ, "-format=ppm", "-page=1", str(cesta)], capture_output=True, check=True)
    return Image.open(io.BytesIO(p.stdout)).convert("RGB")

def cerna(im):
    a = np.asarray(im); g = Image.fromarray(a.max(axis=2))
    return ImageOps.autocontrast(g, cutoff=(1, 30))

def vyrezy(im):
    """dva sloupce jako barevné výřezy; podíly šířky a výšky listu"""
    W, H = im.size
    f = lambda x0, y0, x1, y1: im.crop((int(W*x0), int(H*y0), int(W*x1), int(H*y1)))
    return {"a": f(.015, .575, .258, .955), "b": f(.232, .50, .462, .955)}

if __name__ == "__main__":
    zdroj, cil = map(pathlib.Path, sys.argv[1:3]); cil.mkdir(parents=True, exist_ok=True)
    for f in sorted(zdroj.glob("*.djvu")):
        if (cil / f"{f.stem}-b.png").exists(): continue
        im = nacti(f)
        for k, v in vyrezy(im).items():
            v.save(cil / f"{f.stem}-{k}.jpg", quality=80); cerna(v).save(cil / f"{f.stem}-{k}.png")
