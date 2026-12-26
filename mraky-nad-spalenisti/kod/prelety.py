# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy","geopandas","pyogrio","shapely>=2","requests"]
# ///
"""Kolik denních letních přeletů CALIPSO protne spáleniště a okolí. Čte jen dráhy, žádnou oblačnost."""
import json, warnings
from pathlib import Path
import numpy as np, geopandas as gpd, pandas as pd, requests, shapely
from shapely.geometry import LineString, box
warnings.filterwarnings("ignore")
D = Path(__file__).parent.parent/"data"; OUT = Path(__file__).parent.parent/"vysledky"
SHORT = "CAL_LID_L2_05kmCLay-Standard-V4-51"
INC = np.radians(98.2); E2 = 0.00669438
DRIFT = 360/86400*98.5*60/(2*np.pi)  # stupně otočení Země na radián dráhy

def tracks():
    f = D/"drahy.json"
    if f.exists(): return json.loads(f.read_text())
    out = []
    for y in range(2006, 2019):  # do 2018 letěl CALIPSO těsně za družicí Aqua
        hdr = {}
        while True:
            r = requests.get("https://cmr.earthdata.nasa.gov/search/granules.umm_json", headers=hdr, timeout=120, params={
                "short_name": SHORT, "temporal": f"{y}-06-01T00:00:00Z,{y}-08-31T23:59:59Z",
                "bounding_box": "-142,41,-52,70", "page_size": 1000}); r.raise_for_status()
            items = r.json()["items"]
            for i in items:
                u = i["umm"]
                if not u["GranuleUR"].split(".hdf")[0].endswith("ZD"): continue
                for l in u["SpatialExtent"]["HorizontalSpatialDomain"]["Geometry"]["Lines"]:
                    out.append([y, u["GranuleUR"], [(p["Longitude"], p["Latitude"]) for p in l["Points"]]])
            if "CMR-Search-After" not in r.headers or not items: break
            hdr = {"CMR-Search-After": r.headers["CMR-Search-After"]}
        print(y, sum(o[0] == y for o in out), "drah", flush=True)
    f.write_text(json.dumps(out)); return out

def model(lat):  # vzestupná větev: zeměpisná délka vůči uzlu
    gc = np.arctan((1-E2)*np.tan(np.radians(lat)))
    u = np.arcsin(np.clip(np.sin(gc)/np.sin(INC), -1, 1))
    return np.degrees(np.arctan2(np.cos(INC)*np.sin(u), np.cos(u))) - DRIFT*u

def dense(pts, lats, drop=None):
    p = np.array(pts); k = int(np.argmax(p[:, 1])); p = p[:k+1]
    p = p[p[:, 1] < 80]
    if drop is not None: p = np.delete(p, drop, 0)
    if len(p) < 3 or p[0, 1] > lats[0] or p[-1, 1] < lats[-1]: return None
    res = np.unwrap(p[:, 0]-model(p[:, 1]), period=360)
    return (model(lats)+np.interp(lats, p[:, 1], res)+180) % 360-180

def fires():
    f = D/"pozary.gpkg"
    if f.exists(): return gpd.read_file(f)
    parts = []
    for y in range(2008, 2018):
        z = D/"nbac"/f"NBAC_{y}.zip"
        if not z.exists():
            r = requests.get(f"https://cwfis.cfs.nrcan.gc.ca/downloads/nbac/NBAC_{y}_R3_20261027.zip", timeout=600); r.raise_for_status(); z.write_bytes(r.content)
        g = gpd.read_file(z); g.columns = [c if c == "geometry" else c.upper() for c in g.columns]
        g = g.dissolve("NFIREID").reset_index(); g["rok"] = y; g["km2"] = g.area/1e6
        parts.append(g.loc[g.km2 >= 300, ["NFIREID", "rok", "km2", "geometry"]]); print(y, len(parts[-1]), "požárů", flush=True)
    a = pd.concat(parts); a = gpd.GeoDataFrame(a, crs=parts[0].crs); a["geometry"] = a.simplify(200).buffer(0); a.to_file(f); return a

T = tracks(); lats = np.linspace(42, 69, 541)
err = []
for y, n, p in T[::50]:
    k = int(np.argmax(np.array(p)[:, 1])); lat = np.array(p)[:k+1, 1]; c = [j for j in range(1, len(lat)-1) if 40 < lat[j] < 72]
    for j in c:
        q = dense(p, np.array([lat[j]]), j)
        if q is not None: err.append(abs((q[0]-p[j][0]+180) % 360-180)*111.2*np.cos(np.radians(lat[j])))
print(f"chyba dráhy při vynechání bodu: medián {np.median(err):.1f} km, 95 % {np.percentile(err,95):.1f} km (n={len(err)})")
rows = [(y, n, LineString(zip(d, lats))) for y, n, p in T if (d := dense(p, lats)) is not None and np.ptp(d) < 180]
F = fires(); G = gpd.GeoDataFrame(rows, columns=["rok", "nazev", "geometry"], crs=4326).to_crs(F.crs)
print(len(G), "drah,", len(F), "požárů")
tree = shapely.STRtree(G.geometry.values); rec = []
for f in F.itertuples():
    core = f.geometry.simplify(500).buffer(0)
    ring = core.buffer(60e3).difference(core.buffer(30e3)).simplify(500).buffer(0)
    other = F[(F.NFIREID != f.NFIREID) & (F.rok.between(f.rok-5, f.rok+4))]
    ring = ring.difference(shapely.union_all(other[other.intersects(ring)].geometry.values))
    J = tree.query(box(*ring.bounds)); dy = G.rok.values[J]-f.rok
    J = J[(dy != 0) & (dy >= -5) & (dy <= 4)]; dy = G.rok.values[J]-f.rok
    C = shapely.clip_by_rect(G.geometry.values[J], *ring.bounds)
    for zona, geo in (("spaleniste", core), ("okoli", ring)):
        shapely.prepare(geo); L = np.zeros(len(J)); hit = shapely.intersects(geo, C)
        L[hit] = shapely.length(shapely.intersection(C[hit], geo))/1e3
        for j, d, l in zip(J[L >= 5], dy[L >= 5], L[L >= 5]):
            rec.append((f"{f.rok}-{f.NFIREID}", zona, "pred" if d < 0 else "po", G.nazev.iat[j], l))
R = pd.DataFrame(rec, columns=["pozar", "zona", "obdobi", "drah", "km"]); R.to_csv(OUT/"prelety.csv", index=False)
S = R.groupby(["zona", "obdobi"]).agg(prelety=("drah", "size"), ruzne_drahy=("drah", "nunique"), pozary=("pozar", "nunique"), useky5km=("km", lambda s: int(sum(s//5))))
print(S)
both = R[R.zona == "spaleniste"].groupby("pozar").obdobi.nunique(); print("požárů s přeletem před i po:", int((both == 2).sum()))
print("\n95% přesnost ověření MODIS proti lidaru (procentní body), rozdíl před/po a spáleniště/okolí")
for d in (.10, .15, .20):
    print(f"neshoda {d:.0%}: 1 nezávislý bod na přelet ±{196*np.sqrt((d/S.ruzne_drahy).sum()):.1f}; každý 5km úsek nezávislý ±{196*np.sqrt((d/S.useky5km).sum()):.1f}")
