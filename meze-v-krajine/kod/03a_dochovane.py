"""Dochované meze z LPIS s terénním stupněm: 70 pro zkoušku, 60 jiných pro měření kontrastu."""
import json

import numpy as np
import pyogrio
import shapely
from scipy.ndimage import map_coordinates

from spolecne import DATA, SEED, stary, teren, uloz_json

W = 125
rng = np.random.default_rng(SEED + 1)
g = pyogrio.read_dataframe(next(DATA.glob("evp_*/EVP*.shp")), columns=["ID_EVP", "DRUH_NAZEV"])
g = g[(g.DRUH_NAZEV == "Mez") & g.geometry.notna()]
print("mezí v LPIS:", len(g))


def osa(p):
    """Osa nejmenšího opsaného obdélníku, délka, střední šířka, vyplnění."""
    c = np.array(shapely.minimum_rotated_rectangle(p).exterior.coords)[:4]
    a, b = c[1] - c[0], c[2] - c[1]
    if np.hypot(*a) < np.hypot(*b):
        c, a, b = np.roll(c, -1, 0), b, -a
    L, S = np.hypot(*a), np.hypot(*b)
    return (c[0] + c[3]) / 2, (c[1] + c[2]) / 2, L, p.area / L, p.area / (L * S)


def profil(pole, x0, y1, px, A, B, posuny):
    """Průměr podél úsečky A–B pro příčné posuny (m)."""
    u = (B - A) / np.hypot(*(B - A))
    n = np.array([-u[1], u[0]])
    t = np.arange(0, np.hypot(*(B - A)), 0.5)
    P = A + t[:, None, None] * u + np.asarray(posuny)[None, :, None] * n
    r, c = (y1 - P[..., 1]) / px - 0.5, (P[..., 0] - x0) / px - 0.5
    return np.nanmean(map_coordinates(pole, [r, c], order=1, cval=np.nan), 0)


vybrane, zkouseno = [], 0
for i in rng.permutation(len(g)):
    if len(vybrane) == 130:
        break
    p = g.geometry.iloc[i]
    p = max(shapely.get_parts(p), key=lambda q: q.area)
    A, B, L, sir, vypln = osa(p)
    if L < 60 or sir > 10 or vypln < 0.6:
        continue
    zkouseno += 1
    u = (B - A) / L
    s = rng.uniform(30, L - 30)
    stred = A + s * u + rng.uniform(-30, 30) * np.array([-u[1], u[0]])
    x0, y0 = np.round(stred - W / 2, 1)
    usek = shapely.LineString([A, B]).intersection(shapely.box(x0, y0, x0 + W, y0 + W))
    if usek.length < 60:
        continue
    a, b = np.array(usek.coords)
    idp = int(g.ID_EVP.iloc[i])
    m = 20
    dem = teren(x0 - m, y0 - m, x0 + W + m, y0 + W + m, W + 2 * m, W + 2 * m, DATA / f"dmr/{idp}.tif").astype(float)
    k = sir / 2 + 1
    o = np.array([-k - 8, -k, k, k + 8])
    z = profil(dem, x0 - m, y0 + W + m, 1.0, a, b, o)
    sklon = ((z[1] - z[0]) + (z[3] - z[2])) / 16
    stupen = abs((z[2] - z[1]) - sklon * 2 * k)
    if not stupen >= 0.5:
        continue
    im = np.asarray(stary(x0, y0, x0 + W, y0 + W, 250, DATA / f"okna/lpis_{idp}.jpg"), float)
    if im.std() < 3:
        continue
    vybrane.append(dict(id=idp, x0=x0, y0=y0, osa=[a.tolist(), b.tolist()], sirka=round(sir, 1), stupen=round(stupen, 2)))
print("prošlo rozměrem:", zkouseno, "se stupněm a snímkem:", len(vybrane))
zk, kal = vybrane[:70], vybrane[70:]
kontrast, krok, kontrola = [], [], []
o = np.arange(-14, 14.1, 0.5)
for v in kal:
    im = np.asarray(stary(0, 0, 0, 0, 0, DATA / f"okna/lpis_{v['id']}.jpg"), float)
    a, b = map(np.array, v["osa"])
    for posun, cil in ((0, kontrast), (22, kontrola)):
        q = profil(im, v["x0"], v["y0"] + W, 0.5, a, b, o + posun)
        mist = []
        for s in np.arange(-4, 4.1, 0.5):
            pas = q[np.abs(o - s) <= 1].mean()
            L_, P_ = q[(o - s >= -9) & (o - s <= -4)].mean(), q[(o - s >= 4) & (o - s <= 9)].mean()
            mist.append((abs(pas - (L_ + P_) / 2), pas - (L_ + P_) / 2, P_ - L_))
        mist = [m for m in mist if np.isfinite(m[0])]
        if mist:
            naj = max(mist)
            cil.append(round(naj[1], 1))
            if posun == 0:
                krok.append(round(naj[2], 1))
uloz_json(DATA / "dochovane.json", zk)
uloz_json(DATA / "kontrasty.json", dict(kontrast=kontrast, krok=krok, kontrola=kontrola))
for n, k in (("kontrast", kontrast), ("kontrola o 22 m vedle", kontrola), ("rozdíl sousedů", krok)):
    print(n, len(k), "kvantily |x| 10–90:", np.quantile(np.abs(k), [.1, .25, .5, .75, .9]).round(1))
