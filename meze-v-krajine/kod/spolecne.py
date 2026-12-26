"""Společné cesty a stahování výřezů (S-JTSK, EPSG:5514)."""
import io
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

STUDIE = Path(__file__).resolve().parent.parent
DATA = STUDIE / "data"
VYSLEDKY = STUDIE / "vysledky"
SEED = 20261225

CENIA = "https://gis.cenia.cz/mapcache/ortofotomapa_historicka/wms"
ORTO = "https://ags.cuzk.gov.cz/arcgis1/rest/services/ORTOFOTO/MapServer/export"
DMR = "https://ags.cuzk.gov.cz/arcgis2/rest/services/dmr5g/ImageServer/exportImage"
RUIAN = "https://ags.cuzk.gov.cz/arcgis/rest/services/RUIAN/MapServer"


def stahni(url, params, cil: Path, pauza=0.3) -> bytes:
    """Stáhne jednou, podruhé čte z disku."""
    if cil.exists():
        return cil.read_bytes()
    cil.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url + "?" + urllib.parse.urlencode(params),
                                 headers={"User-Agent": "vyzkum-meze/0.1"})
    for pokus in range(4):
        try:
            b = urllib.request.urlopen(req, timeout=90).read()
            break
        except OSError as e:
            if pokus == 3 or getattr(e, "code", 0) == 404:
                raise
            time.sleep(5 * (pokus + 1))
    cil.write_bytes(b)
    time.sleep(pauza)
    return b


def stary(x0, y0, x1, y1, px, cil) -> Image.Image:
    b = stahni(CENIA, dict(SERVICE="WMS", VERSION="1.1.1", REQUEST="GetMap", LAYERS="orto",
                           STYLES="", SRS="EPSG:5514", BBOX=f"{x0},{y0},{x1},{y1}",
                           WIDTH=px, HEIGHT=px, FORMAT="image/png"), cil)
    return Image.open(io.BytesIO(b)).convert("L")


def dnesni(x0, y0, x1, y1, px, cil) -> Image.Image:
    b = stahni(ORTO, dict(bbox=f"{x0},{y0},{x1},{y1}", bboxSR=5514, imageSR=5514,
                          size=f"{px},{px}", format="jpg", f="image"), cil)
    return Image.open(io.BytesIO(b)).convert("RGB")


def teren(x0, y0, x1, y1, w, h, cil):
    import tifffile
    b = stahni(DMR, dict(bbox=f"{x0},{y0},{x1},{y1}", bboxSR=5514, imageSR=5514, size=f"{w},{h}",
                         format="tiff", pixelType="F32", interpolation="RSP_BilinearInterpolation",
                         f="image"), cil)
    return tifffile.imread(io.BytesIO(b))


def uloz_json(cesta: Path, obj):
    cesta.parent.mkdir(parents=True, exist_ok=True)
    cesta.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n")
