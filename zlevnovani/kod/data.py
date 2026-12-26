"""Stažení a čtení dat. Nic nepočítá."""
import csv, gzip, hashlib, io, json, pathlib, subprocess, time, zipfile
import numpy as np, pandas as pd

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"
EU = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/{}?format=TSV&compressed=true"
CA = "https://www150.statcan.gc.ca/n1/tbl/csv/18100266-eng.zip"
JP = "https://www.stat-search.boj.or.jp/api/v1/"
ROKY = {"spotrebitel": range(1996, 2026), "vyrobce": range(2000, 2026), "kontrola": range(1985, 2026)}

# služby mezi čtyřmístnými položkami spotřebitelských cen (zbytek je zboží)
SLUZBY = ("CP0314 CP0322 CP0411 CP0432 CP0441 CP0442 CP0443 CP0444 CP0513 CP0533 CP0562 CP0723 CP0724 "
          "CP0731 CP0732 CP0733 CP0734 CP0735 CP0736 CP0810 CP0830 CP0915 CP0923 CP0935 CP0941 CP0942 CP0943 CP0960 "
          "CP1010 CP1020 CP1030 CP1040 CP1050 CP1111 CP1112 CP1120 CP1211 CP1240 CP1252 CP1253 CP1254 CP1255 "
          "CP1262 CP1270").split()


def stahni(url, soubor, pauza=2):
    cil = DATA / soubor
    if not cil.exists():
        cil.parent.mkdir(parents=True, exist_ok=True)
        dil = cil.with_suffix(cil.suffix + ".dil")
        subprocess.run(["curl", "-sS", "--fail", "--compressed", "-m", "280", "-o", dil, url], check=True)
        dil.rename(cil)
        time.sleep(pauza)
    return cil


def otisky():
    s = ["prc_hicp_aind.tsv.gz", "sts_inppd_a.tsv.gz", "statcan-18100266.zip"] + sorted(f"boj/{f.name}" for f in (DATA / "boj").glob("*"))
    return {f: hashlib.sha256((DATA / f).read_bytes()).hexdigest() for f in s}


def eurostat(sada):
    """vrátí (hodnoty, příznaky) se sloupci klíče a letopočty"""
    cil = DATA / f"{sada}.tsv.gz"
    if not cil.exists():
        dil = cil.with_suffix(".dil")
        subprocess.run(["curl", "-sS", "--fail", "-m", "280", "-o", dil, EU.format(sada)], check=True)
        dil.rename(cil)
        time.sleep(2)
    e = pd.read_csv(io.BytesIO(gzip.decompress(cil.read_bytes())), sep="\t", dtype=str)
    k = e.iloc[:, 0].str.split(",", expand=True)
    k.columns = e.columns[0].split("\\")[0].split(",")
    cas = [c.strip() for c in e.columns[1:]]
    cas = [int(c) if c.isdigit() else c for c in cas]
    cisla = e.iloc[:, 1:].apply(lambda c: pd.to_numeric(c.str.extract(r"^\s*(-?\d+\.?\d*)")[0], errors="coerce"))
    znaky = e.iloc[:, 1:].apply(lambda c: c.str.extract(r"([a-z]+)\s*$")[0])
    cisla.columns = znaky.columns = cas
    return pd.concat([k, cisla], axis=1), pd.concat([k, znaky], axis=1)


def spotrebitel(D, elektronika=False, sluzby=True):
    m = ((D.unit == "INX_A_AVG") & D.coicop.str.match(r"^CP\d{4}$")
         & ~D.coicop.str.match(r"^CP(06|045|0722)") & ~D.geo.str.match(r"^(EU|EA|EEA|TR)"))
    if not elektronika:
        m &= ~D.coicop.str.match(r"^CP(08|091)")
    if not sluzby:
        m &= ~D.coicop.isin(SLUZBY)
    return D[m].rename(columns={"coicop": "polozka"})


def vyrobce(D):
    m = ((D.unit == "I21") & D.nace_r2.str.match(r"^C\d{4}$") & D.geo.isin(["DE", "FR", "IT", "SE"])
         & ~D.nace_r2.str.match(r"^C(19|20|24|26|21|3250)"))
    return D[m].rename(columns={"nace_r2": "polozka"})


def kostka(D, roky, min_zemi=2):
    """logaritmy cen: rok x země x položka; NaN = země nemá položku úplnou"""
    roky = list(roky)
    D = D[(D[roky] > 1).all(axis=1)]
    D = D[D.polozka.map(D.polozka.value_counts()) >= min_zemi]
    if D.duplicated(["geo", "polozka"]).any():
        raise ValueError("řada je v datech dvakrát")
    W = D.set_index(["geo", "polozka"])[roky]
    zeme, pol = sorted(D.geo.unique()), sorted(D.polozka.unique())
    W = W.reindex(pd.MultiIndex.from_product([zeme, pol])).to_numpy(float)
    return np.log(W).T.reshape(len(roky), len(zeme), len(pol)), zeme, pol


def japonsko():
    """299 řad od roku 1985 a zvlášť řady začínající 1986–2005; rok x položka"""
    m = json.loads(stahni(JP + "getMetadata?format=json&lang=en&db=PR01", "boj/meta.json", 3).read_text())["RESULTSET"]
    zac = {x["SERIES_CODE"]: str(x["START_OF_THE_TIME_SERIES"]) for x in m
           if x["SERIES_CODE"].startswith("PRCG20_22") and x["CATEGORY"].endswith("Producer Price Index")
           and x["NAME_OF_TIME_SERIES"].startswith("Commodity/") and str(x["START_OF_THE_TIME_SERIES"]) <= "200501"}
    kody, radky = sorted(zac), []
    for i in range(0, len(kody), 100):
        f = stahni(JP + "getDataCode?format=csv&lang=en&db=PR01&startDate=198501&endDate=202512&code="
                   + ",".join(kody[i:i + 100]), f"boj/{i:04d}.csv", 3)
        for r in csv.reader(io.StringIO(f.read_text("latin1"))):
            if r and r[0] in zac and r[7] not in ("", "null"):
                radky.append((r[0], int(r[6]) // 100, float(r[7])))
    R = pd.DataFrame(radky, columns=["p", "rok", "v"]).groupby(["p", "rok"]).v.agg(["mean", "size"]).reset_index()
    return R[R["size"] == 12].pivot(index="rok", columns="p", values="mean").reindex(ROKY["kontrola"])


def kanada():
    """průměrné roční ceny, rok x položka, jen řady úplné od roku 1985"""
    with zipfile.ZipFile(stahni(CA, "statcan-18100266.zip")) as z:
        d = pd.read_csv(z.open("18100266.csv"), dtype=str, encoding="utf-8-sig")
    sl = [c for c in d.columns if "NAPCS" in c][0]
    d["VALUE"] = pd.to_numeric(d.VALUE, errors="coerce")
    d["rok"] = d.REF_DATE.str[:4].astype(int)
    R = d.dropna(subset="VALUE").groupby([sl, "rok"]).VALUE.agg(["mean", "size"]).reset_index()
    return R[R["size"] == 12].pivot(index="rok", columns=sl, values="mean").reindex(ROKY["kontrola"]).dropna(axis=1)
