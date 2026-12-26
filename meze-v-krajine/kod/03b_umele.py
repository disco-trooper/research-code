"""100 umělých mezí a 100 umělých styků ve skutečných oknech; zamíchá s dochovanými a uloží klíč."""
import json
from urllib.error import HTTPError

import numpy as np
import pandas as pd
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
from scipy.special import ndtr

from spolecne import DATA, SEED, VYSLEDKY, stary, uloz_json

W, PX = 125, 250
rng = np.random.default_rng(SEED + 2)
rnd_kryti = np.random.default_rng(SEED + 3)
K = json.loads((DATA / "kontrasty.json").read_text())
los = pd.read_csv(VYSLEDKY / "losovani.csv")
yy, xx = np.mgrid[0:PX, 0:PX]
E = (xx + 0.5) / 2 - W / 2   # metry od středu, východ
N = W / 2 - (yy + 0.5) / 2   # sever


def volna_cara(im):
    """Čára uvnitř jednoho pole: ±12 m kolem ní nemá průměrný profil vlastní linii."""
    hladky = gaussian_filter(im, 6)
    nej = None
    for _ in range(150):
        uh, d = rng.uniform(0, np.pi), rng.uniform(-30, 30)
        u, n = np.array([np.cos(uh), np.sin(uh)]), np.array([-np.sin(uh), np.cos(uh)])
        t = np.arange(-90, 90, 0.5)
        P = d * n + t[:, None] * u
        t = t[(np.abs(P) < W / 2).all(1)]
        if len(t) < 200:
            continue
        o = np.arange(-12, 12.1, 0.5)
        Q = d * n + t[:, None, None] * u + o[None, :, None] * n
        rc = [(W / 2 - Q[..., 1]) * 2 - 0.5, (Q[..., 0] + W / 2) * 2 - 0.5]
        q = np.nanmean(map_coordinates(im, rc, order=1, cval=np.nan), 0)
        q = gaussian_filter1d(q, 1)
        odch = np.abs(q - np.polyval(np.polyfit(o, q, 1), o)).max()
        zrno = np.nanstd(map_coordinates(im - hladky, rc, order=1, cval=np.nan))
        podel = np.nanstd(map_coordinates(hladky, rc, order=1, cval=np.nan))
        if odch < 2.5 and zrno < 10 and podel < 10 and (nej is None or odch < nej[0]):
            nej = odch, uh, d, t[0], t[-1]
    return nej


def sum1d(t, delka):
    s = gaussian_filter1d(rng.normal(size=800), delka / 0.25)
    return np.interp(t, np.linspace(-100, 100, 800), s / s.std())


typy = [("mez", s) for s in [1] * 25 + [2] * 50 + [3] * 25] + [("styk", i % 2) for i in range(100)]
okna, zkouseno = [], 0
while len(okna) < 200:
    r = los.iloc[rng.integers(len(los))]
    x0, y0 = r.x0 + rng.integers(-8000, 8000), r.y0 + rng.integers(-8000, 8000)
    if ((los.x0 - x0).between(-600, 200) & (los.y0 - y0).between(-600, 200)).any():
        continue
    zkouseno += 1
    try:
        im = np.asarray(stary(x0, y0, x0 + W, y0 + W, PX, DATA / f"okna/baze_{x0}_{y0}.jpg"), float)
    except HTTPError:  # mimo pokrytí snímky
        continue
    if im.std() < 3 or (c := volna_cara(im)) is None:
        continue
    typ, par = typy[len(okna)]
    _, uh, d, t0, t1 = c
    u, n = np.array([np.cos(uh), np.sin(uh)]), np.array([-np.sin(uh), np.cos(uh)])
    t, o = E * u[0] + N * u[1], E * n[0] + N * n[1] - d
    o = o - 0.4 * sum1d(t, 8)
    krok, kontrast = float(rng.choice(K["krok"])), float(rng.choice(K["kontrast"]))
    sirka = par if typ == "mez" else (rng.uniform(0.3, 0.6) if par else 0)
    s = 0.6
    pole = krok * (ndtr(o / s) - 0.5)
    if sirka:
        w = sirka * np.clip(1 + 0.2 * sum1d(t, 6), 0.5, 1.5)
        pole += kontrast * (1 + 0.25 * sum1d(t, 5)) * (ndtr((o + w / 2) / s) - ndtr((o - w / 2) / s))
    okna.append(dict(im=np.clip(im + pole, 0, 255), typ=typ, sirka=round(float(sirka), 2), krok=krok,
                     kontrast=kontrast if sirka else 0, cil=[(d * n + a * u + W / 2).tolist() for a in (t0, t1)],
                     x0=int(x0), y0=int(y0)))
print("prohledáno oken:", zkouseno, "použito:", len(okna))
for v in json.loads((DATA / "dochovane.json").read_text()):
    im = np.asarray(Image.open(DATA / f"okna/lpis_{v['id']}.jpg").convert("L"), float)
    o0 = np.array([v["x0"], v["y0"]])
    okna.append(dict(im=im, typ="dochovana", sirka=v["sirka"], stupen=v["stupen"], id=v["id"],
                     cil=[(np.array(p) - o0).tolist() for p in v["osa"]], x0=v["x0"], y0=v["y0"]))
klic = {}
(DATA / "zkusebni").mkdir(exist_ok=True)
for k, i in enumerate(rnd_kryti.permutation(len(okna)), 1):
    w = okna[i]
    Image.fromarray(w.pop("im").round().astype("uint8")).save(DATA / f"zkusebni/w{k:03d}.png")
    klic[f"w{k:03d}"] = w
uloz_json(DATA / "klic.json", klic)
