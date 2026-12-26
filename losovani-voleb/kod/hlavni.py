"""Hlavní výpočet podle PLAN.md: dostává kandidátka úřadujícího starosty číslo 1 častěji než 1/k?

  --test    náhodná čísla místo skutečných, vložená manipulace 0, 1, 2 a 3 %
  --zamek   SHA-256 dat a kódu a konečné počty losování do vysledky/zamek_hlavni.json
  --ostry   jediný skutečný běh; s --nahodna --vystup ADRESAR jen zkouška celé cesty s náhodnými čísly

Vylosovaná čísla se se starostou spojují jen v --ostry bez --nahodna.
Losování = jeden volební obvod: obvody téhož zastupitelstva losují zvlášť.
"""
import argparse, datetime, hashlib, json, os, subprocess, sys
import numpy as np
from starosta import *
VYSLEDKY = KOREN / "vysledky"
ZAMEK, VYSLEDEK = VYSLEDKY / "zamek_hlavni.json", "hlavni_vysledek.json"
KOD = ["hlavni.py", "starosta.py", "spolecne.py", "pyproject.toml", "uv.lock"]
ZNAME = json.loads((KOREN / "data/zname_obce.json").read_text()) if (KOREN / "data/zname_obce.json").exists() else []  # jména dvou předem známých obcí nezveřejňujeme, viz README
ALFA, OPAKOVANI = 0.05, 2000
KLIC = ["rok", "KODZASTUP", "COBVODU"]

def registr(rok):
    z = radne(zastupitelstva(rok), rok)
    return z, z.filter(pl.col.STAV_OBCE == "0").unique("KODZASTUP")
def jen_radne(d, rok): return radne(d, rok) if "DATUMVOLEB" in d.columns else d

def pripady(rok, vlastni=True):
    """Losování s aspoň dvěma listinami a právě jednou listinou starosty. OSTRANA = listina starosty."""
    z, zz = registr(rok)
    ma_vlastni = pl.col.REGURAD == pl.col.KODZASTUP
    zz = zz.filter(ma_vlastni if vlastni else ~ma_vlastni)
    k = oznac(jen_radne(kandidati(rok), rok), z).filter(pl.col.starosta).select("KODZASTUP", "COBVODU", "OSTRANA").unique()
    k = k.filter(pl.len().over("KODZASTUP") == 1)
    n = jen_radne(strany(rok), rok).group_by("KODZASTUP", "COBVODU").agg(k=pl.col.OSTRANA.n_unique().cast(pl.Int64))
    return (k.join(zz.select("KODZASTUP", "NAZEVZAST", "REGURAD"), on="KODZASTUP").join(n, on=["KODZASTUP", "COBVODU"])
      .filter(pl.col.k >= 2).with_columns(rok=pl.lit(rok)).sort(*KLIC))

def nejsilnejsi_souper(rok, u):
    """Soupeř s nejvíc zastupiteli z minulých voleb (známo před losem, na rozdíl od hlasů). Nerozhodné vynechá."""
    if rok == ROKY[0]: return u.clear()
    jm = ["KODZASTUP", "JMENO", "PRIJMENI"]
    m = jen_radne(kandidati(rok - 4), rok - 4).filter(pl.col.MANDAT.is_in(["1", "A"])).select(*jm, v0=pl.col.VEK.cast(pl.Int32))
    d = jen_radne(kandidati(rok), rok).with_columns(v=pl.col.VEK.cast(pl.Int32)).join(m, on=jm)
    d = d.filter((pl.col.v - pl.col.v0).is_between(3, 5)).unique([*jm, "COBVODU", "OSTRANA"])
    d = d.group_by("KODZASTUP", "COBVODU", "OSTRANA").len("zast").join(u.select("KODZASTUP", "COBVODU", "OSTRANA"), on=["KODZASTUP", "COBVODU", "OSTRANA"], how="anti")
    d = d.filter(pl.col.zast == pl.col.zast.max().over("KODZASTUP", "COBVODU")).filter(pl.len().over("KODZASTUP", "COBVODU") == 1)
    return u.drop("OSTRANA").join(d.select("KODZASTUP", "COBVODU", "OSTRANA"), on=["KODZASTUP", "COBVODU"]).select(u.columns)

def poradi(rok, nahodna, rng=None):
    """Pořadí každé listiny mezi zbylými v obvodu. S nahodna=True se skutečná čísla vůbec nenačtou."""
    s = jen_radne(strany(rok) if nahodna else strany_s_cislem(rok), rok).sort("KODZASTUP", "COBVODU", "OSTRANA")
    c = pl.Series(rng.random(s.height)) if nahodna else s["POR_STR_HL"].cast(pl.Int64)
    s = s.select("KODZASTUP", "COBVODU", "OSTRANA", c=c, rok=pl.lit(rok))
    sk = ["KODZASTUP", "COBVODU"]
    if s["c"].null_count() or s.filter(pl.col.c < 0).height or s.select(*sk, "c").is_duplicated().any() or s.select(*sk, "OSTRANA").is_duplicated().any():
        raise SystemExit(f"{rok}: chybějící, záporná nebo opakovaná čísla listin")
    return s.with_columns(poradi=pl.col.c.rank("ordinal").over(sk)).drop("c")

def rozdeleni(p):
    d = np.array([1.0])
    for x in p: d = np.convolve(d, [1 - x, x])
    return d
def soucet(x, k):
    """Přesný jednostranný test, odhad podílu a horní mez 95 % při modelu m + (1-m)/k."""
    k = np.asarray(k, float); n = len(k)
    if n == 0: return dict(losovani=0)
    e = float((1 / k).sum()); d = rozdeleni(1 / k)
    lo, hi = 0.0, 1.0
    for _ in range(22):
        m = (lo + hi) / 2
        if rozdeleni(m + (1 - m) / k)[:x + 1].sum() > ALFA: lo = m
        else: hi = m
    return dict(losovani=n, pozorovano=int(x), ocekavano=round(e, 2), p=float(min(1, d[x:].sum())), p_opacny_smer=float(min(1, d[:x + 1].sum())),
      odhad_podilu=max(0.0, (x - e) / (n - e)), horni_mez_95=hi)
def spocti(u, misto=1): return soucet(int((u["poradi"] == misto).sum()), u["k"].to_numpy())

def sestav():
    v = {r: pripady(r) for r in ROKY}
    c = {r: pripady(r, False).join(v[r].select("REGURAD").unique(), on="REGURAD", how="semi") for r in ROKY}
    s = {r: nejsilnejsi_souper(r, v[r]) for r in ROKY}
    f = lambda d: pl.concat(d.values())
    return f(v), f(c), f(s)
def bez_znamych(u): return u.filter(~pl.col.NAZEVZAST.is_in(ZNAME))

def vypocet(sady, nahodna, rng=None):
    c = pl.concat([poradi(r, nahodna, rng) for r in ROKY])
    vse, cizi, souper = (d.join(c, on=[*KLIC, "OSTRANA"], how="left", maintain_order="left") for d in sady)
    if any(d["poradi"].null_count() for d in (vse, cizi, souper)): raise SystemExit("listina bez čísla")
    u = bez_znamych(vse); h = spocti(u)
    nalez = h["p"] <= ALFA
    zaver = ("První místa neodpovídají náhodě. Před zveřejněním je nutný nezávislý přepočet." if nalez else
      f"Odchylku jsme nenašli. Horní mez podílu (95 %): {100 * h['horni_mez_95']:.2f} %.")
    ciz = bez_znamych(cizi)
    vlastni_tyz = u.join(ciz.select("rok", "REGURAD").unique(), on=["rok", "REGURAD"], how="semi")
    return dict(hlavni=h, nalez=nalez, zaver=zaver, vedlejsi=dict(
      s_dvema_znamymi_obcemi=spocti(vse),
      tentyz_urad=dict(pro_sebe=spocti(vlastni_tyz), pro_jine_obce=spocti(ciz)),
      nejsilnejsi_souper=spocti(bez_znamych(souper)),
      starosta_na_cisle_2=spocti(u, 2),
      po_volbach={str(r): spocti(u.filter(pl.col.rok == r)) for r in ROKY}))

def pocty(sady):
    vse, cizi, souper = sady; u = bez_znamych(vse); k = u["k"].to_numpy()
    sf = rozdeleni(1 / k)[::-1].cumsum()[::-1]; krit = int(np.argmax(sf <= ALFA))
    return dict(hlavni=u.height, s_dvema_znamymi_obcemi=vse.height, po_volbach={str(r): u.filter(pl.col.rok == r).height for r in ROKY},
      pro_jine_obce=bez_znamych(cizi).height, nejsilnejsi_souper=bez_znamych(souper).height,
      ocekavano_nahodou=round(float((1 / k).sum()), 2), kriticky_pocet=krit, presna_hladina=float(sf[krit]),
      k_rozdeleni={str(a): b for a, b in sorted(u["k"].value_counts().rows())})
def otisky():
    h = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
    data = {f"csu/kv{r}_reg/csv_od/{c}.csv": h(DATA / f"csu/kv{r}_reg/csv_od/{c}.csv") for r in ROKY for c in ("kvrk", "kvros", "kvrzcoco")}
    return dict(data=data, kod={f"kod/{f}": h(KOREN / "kod" / f) for f in KOD})
def uloz(f, d): f.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
def ted(): return datetime.datetime.now().astimezone().isoformat(timespec="seconds")

def test():
    sady = sestav(); u = bez_znamych(sady[0]); k = u["k"].to_numpy(); p = pocty(sady)
    rng = np.random.default_rng(SEMINKO); zac = np.r_[0, k.cumsum()[:-1]]; vys = {}
    for m in (0.0, 0.01, 0.02, 0.03):
        n1 = np.empty(OPAKOVANI, int)
        for i in range(OPAKOVANI):
            los = rng.random(k.sum())  # listina starosty je v každém losování první
            prvni = los[zac] == np.minimum.reduceat(los, zac)
            n1[i] = (prvni | (rng.random(len(k)) < m)).sum()
        q = rozdeleni(m + (1 - m) / k)
        vys[f"{m:.0%}"] = dict(nalez_podil=float((n1 >= p["kriticky_pocet"]).mean()), presne=float(q[p["kriticky_pocet"]:].sum()),
          prumerny_odhad=float((np.maximum(0, n1 - (1 / k).sum()) / (len(k) - (1 / k).sum())).mean()))
        print(m, vys[f"{m:.0%}"])
    uloz(VYSLEDKY / "test_hlavni.json", dict(poznamka="náhodná čísla, skutečná se nečtou", opakovani=OPAKOVANI, pocty=p, vlozeno=vys))

def zamek():
    if (VYSLEDKY / VYSLEDEK).exists(): raise SystemExit("ostrý běh už proběhl, zámek nelze měnit")
    for r in ROKY: poradi(r, False)  # jen úplnost čísel, bez vazby na starosty
    d = dict(zamceno=ted(), **otisky(), pocty=pocty(sestav())); uloz(ZAMEK, d); print(json.dumps(d["pocty"], ensure_ascii=False))

def ostry(nahodna, vystup):
    cil = (vystup or VYSLEDKY).resolve()
    if nahodna != (vystup is not None): raise SystemExit("--nahodna a --vystup patří k sobě")
    if nahodna and cil.is_relative_to(VYSLEDKY.resolve()): raise SystemExit("zkouška musí zapisovat mimo vysledky/")
    if not ZAMEK.exists(): raise SystemExit("chybí zámek")
    z = json.loads(ZAMEK.read_text()); o = otisky()
    zmeny = [f for c in ("data", "kod") for f in z[c].keys() | o[c].keys() if z[c].get(f) != o[c].get(f)]
    if zmeny: raise SystemExit("změněné soubory: " + ", ".join(sorted(zmeny)))
    cesty = [str(ZAMEK), *(str(KOREN / "kod" / f) for f in KOD)]
    git = lambda *a: subprocess.run(["git", "-C", str(KOREN), *a, "--", *cesty], capture_output=True, text=True)
    if git("ls-files", "--error-unmatch").returncode or git("status", "--porcelain").stdout.strip(): raise SystemExit("zámek nebo kód není uložen v gitu")
    sady = sestav()
    if pocty(sady) != z["pocty"]: raise SystemExit("počty losování nesouhlasí se zámkem")
    try: fd = os.open(cil / VYSLEDEK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)  # vznikne před načtením čísel: druhý běh nejde
    except FileExistsError: raise SystemExit("ostrý běh už proběhl")
    with os.fdopen(fd, "w") as f: f.write('{"stav": "spuštěno, nedokončeno"}\n')
    v = vypocet(sady, nahodna, np.random.default_rng() if nahodna else None)
    d = dict(druh="ZKOUŠKA S NÁHODNÝMI ČÍSLY" if nahodna else "ostrý běh", dokonceno=ted(), zamek_sha256=hashlib.sha256(ZAMEK.read_bytes()).hexdigest(), **v)
    uloz(cil / VYSLEDEK, d); print(json.dumps(d, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); g = a.add_mutually_exclusive_group(required=True)
    for r in ("--test", "--zamek", "--ostry"): g.add_argument(r, action="store_true")
    a.add_argument("--nahodna", action="store_true"); a.add_argument("--vystup", type=Path); a = a.parse_args()
    if not a.ostry and (a.nahodna or a.vystup): sys.exit("--nahodna a --vystup patří jen k --ostry")
    if a.test: test()
    elif a.zamek: zamek()
    else: ostry(a.nahodna, a.vystup)
