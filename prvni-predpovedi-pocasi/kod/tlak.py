"""Nezávislá kontrola: směr větru z ranního tlaku (Weather Rescue, soubory SEF *.tsv, CC BY 4.0).
Rovina proložená tlakem s vahou podle vzdálenosti od kraje dá spád; vítr fouká podél izobar, nízký tlak vlevo. Stálé stočení u země se naučí z jiných let."""
import csv, datetime as dt
import numpy as np
from jadro import D0, DNI, IX, R, ROK, stred
from vitr import KRAJE, STANICE
POLOHA = dict(thurso=(58.6, -3.5), wick=(58.4, -3.1), nairn=(57.6, -3.9), aberdeen=(57.2, -2.1), leith=(56, -3.2), ardrossan=(55.6, -4.8), greenock=(55.9, -4.8), berwick=(55.8, -2), portrush=(55.2, -6.7),
    greencastle=(55.2, -7), galway=(53.3, -9.1), valentia=(51.9, -10.3), queenstown=(51.8, -8.3), capeclear=(51.4, -9.5), rochespoint=(51.8, -8.3), liverpool=(53.4, -3), holyhead=(53.3, -4.6), pembroke=(51.7, -5),
    milford=(51.7, -5), bristol=(51.5, -2.6), shields=(55, -1.4), scarborough=(54.3, -.4), hull=(53.7, -.3), yarmouth=(52.6, 1.7), penzance=(50.1, -5.5), plymouth=(50.4, -4.1), weymouth=(50.6, -2.5), portland=(50.5, -2.4),
    portsmouth=(50.8, -1.1), dover=(51.1, 1.3), london=(51.5, -.1), kew=(51.5, -.3))


def nacti(slozka):
    """[(šířka, délka, řada tlaku)] v hPa; ranní hodnoty 7–10 h."""
    out = []
    for f in sorted(slozka.glob("*.tsv")):
        L = f.read_text().splitlines(); h = dict(l.split("\t")[:2] for l in L[:12] if "\t" in l); p = np.full(DNI, np.nan)
        for r in csv.DictReader(L[12:], delimiter="\t"):
            i = dt.date(int(r["Year"]), int(r["Month"]), int(r["Day"])).toordinal() - D0
            if 0 <= i < DNI and 7 <= int(r["Hour"]) <= 10 and r["Value"] not in ("", "NA", "-999", "-999.9"): p[i] = float(r["Value"])
        out.append((float(h["Lat"]), float(h["Lon"]), p))
    return out


def smery(rady):
    """{kraj: směr podle tlaku pro každý den}, NaN při méně než pěti stanicích nebo nepatrném spádu."""
    la, lo = np.array([x[0] for x in rady]), np.array([x[1] for x in rady]); P = np.array([x[2] for x in rady]); out = {}
    for k, S in KRAJE.items():
        a, b = np.mean([POLOHA[s] for s in S], 0); x, y = (lo - b) * 111.2 * np.cos(a * R), (la - a) * 111.2; w = np.exp(-(x * x + y * y) / (2 * 400 ** 2)); u = np.full(DNI, np.nan)
        for d in range(DNI):
            ok = ~np.isnan(P[:, d])
            if ok.sum() < 5: continue
            q = np.sqrt(w[ok]); g = np.linalg.lstsq(np.stack([np.ones(ok.sum()), x[ok], y[ok]], 1) * q[:, None], P[ok, d] * q, rcond=None)[0]
            if np.hypot(g[1], g[2]) > .002: u[d] = np.arctan2(g[2], -g[1]) / R % 360      # 0,2 hPa na 100 km
        out[k] = u
    return out


def delta(den, k, c, w, stredy, O8, geo):
    """Rozdíl zásahů FitzRoye a kombinace proti směru z tlaku; vrací rozdíl a masku dnů, kde tlak stačí."""
    vz = {q: stred(O8[:, IX[q]]) for q in set(k)}; z = np.full(len(den), np.nan)
    for q in set(k):
        ma = (~np.isnan(O8[:, IX[q]])).any(1) & ~np.isnan(geo[q]); t = (np.arctan2(vz[q][:, 1], vz[q][:, 0]) / R - geo[q]) * R
        for r in np.unique(ROK[den + 1]):
            j = ma & (ROK != r); sto = np.arctan2(np.sin(t[j]).sum(), np.cos(t[j]).sum()) / R; i = (k == q) & (ROK[den + 1] == r); z[i] = geo[q][den[i] + 1] + sto
    ok = ~np.isnan(z); tr = lambda s: np.abs((z - s + 180) % 360 - 180) <= w / 2
    return tr(c).astype(float) - tr(stredy), ok
