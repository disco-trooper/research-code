"""Od přepisů k výpočtu: sestav.py <složka s klic.json, A/, B/, barvy/>
Vytvoří predpoved.csv, skutecnost.csv, meze.json (L1, L2, L4), clovek.csv (100 polí pro kontrolu naslepo) a k-pohledu.txt.
Předpověď a skutečnost spolu nesrovnává. O sporu nerozhoduje: pole, kde A a B nedají stejnou výseč, vypadne."""
import csv, datetime as dt, json, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from vitr import KRAJE, MINULE, ODKAZ, ZAKLAD, bod, kraj, sloupec, stanice, vysec
D = Path(sys.argv[1]); klic = json.loads((D / "klic.json").read_text()); DNY = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
nac = lambda k, f: json.loads((D / k / f"{f}.json").read_text()); cele = set(json.loads((D / "vyrezy" / "cele.json").read_text()))


def den_sloupce(nadpis, d, poradi):
    """Smí sloupec platit pro den d + poradi? Výslovný den musí souhlasit; „before/till X“ musí daný den zahrnout (pravidlo 15)."""
    s = nadpis.lower(); m = re.search(r"\b(mon|tue|wed|thu|fri|sat|sun)", s); cil = (d.weekday() + poradi) % 7
    if MINULE.search(re.sub(r"next report", "", s)) and not re.search("probable|expected|before|till", s): return False
    if re.search("before|till", s): return poradi == 1 if not m else (DNY.index(m[1]) - d.weekday() - 1) % 7 + 1 >= poradi
    return bool(m) and DNY.index(m[1]) == cil


def pole(k, f, d):
    """{(kraj, den): (výseč, text, zdroj)}; zdroj = kraj, z něhož odkaz převzal směr."""
    j = nac(k, f); R = [r for r in j["rows"] if re.search("[a-z]", r["district"].lower())]; out = {}; kr = [kraj(r["district"]) for r in R]
    if "severovychod63" in kr: kr = ["jihovychod63" if x == "jihovychod" else x for x in kr]
    tx = {s: [str(r.get(s) or "") for r in R] for s in ("left", "right")}; sl = ["left", "right"] if any(x.strip() for x in tx["right"]) else ["left"]
    nad = {s: str(j.get(f"{s}_heading") or "") for s in sl}
    if sl == ["left"] and not nad["left"]: nad["left"] = str(j.get("heading") or "")
    if len(sl) == 2 and MINULE.search(nad["left"]): sl = ["right"]
    for i, s in enumerate(sl):
        zdroj = []
        for n, t in enumerate(tx[s]): m = ODKAZ.match(t); zdroj.append(zdroj[-1] if m and zdroj and vysec(t[m.end():])[0] is None else n)
        for n, t in enumerate(sloupec(tx[s])):
            if kr[n]: out[kr[n], i + 1] = (vysec(t), t.strip(), {kr[n], kr[zdroj[n]]}, s, den_sloupce(nad[s], d, i + 1))
    return out


def barevna(f, P):
    """{(kraj, sloupec): (původní, opravený)}: stačí hlášení kteréhokoli ze tří čtení. Bez znění od zvláštního čtení je dvojice prázdná."""
    out = {}; z = nac("barvy", f); podzim = any(q[0] == "severovychod63" for q in P)
    def kk(t):
        try: q = kraj(t)
        except ValueError: return None
        return "jihovychod63" if podzim and q == "jihovychod" else q
    for k in "AB":
        for x in nac(k, f).get("red_corrections") or []:
            strany = [x] if isinstance(x, str) else []      # Gemini hlásí po sloupcích
            for t in strany:
                for s in ("left", "right"):
                    if s in t.lower() and kk(t): out[kk(t), s] = ("", "")
        r = nac(k, f).get("red_corrections") or []
        if len(r) == 2 and all(isinstance(x, (list, type(None))) for x in r):
            for s, L in zip(("left", "right"), r):
                for t in L or []:
                    if kk(str(t)): out[kk(str(t)), s] = ("", "")
    for c in z["corrections"]:
        if kk(c["district"]): out[kk(c["district"]), c["column"].lower()] = (str(c["original"]), str(c["corrected"]))
    b = z["bodu"]; return out, max(b.values()) > .001 and not out


F = []; pohled = []; spatne_dny = 0
for f in sorted(x for x in klic if x[0] == "p"):
    d = dt.date.fromisoformat(klic[f]); a, b = pole("A", f, d), pole("B", f, d); bar, divne = barevna(f, a | b)
    if divne: pohled.append(f"{f}: na listu je barevný inkoust, ale žádné čtení nehlásí opravu směru")
    for q in sorted(set(a) | set(b)):
        va, vb = a.get(q), b.get(q); x = va or vb; s = x[3]; zn = [bar[z, s] for z in x[2] if (z, s) in bar]
        shoda = bool(va and vb and va[0] == vb[0]); ok = shoda and va[0][0] is not None and va[4] and vb[4]
        spatne_dny += shoda and va[0][0] is not None and not ok
        stav = "spor" if not shoda else "bez smeru" if va[0][0] is None else "nadpis" if not ok else "barva" if zn else "ok"
        v = va[0][0] if shoda and va[0][0] else ("", ""); pu, op = ([vysec(t)[0] or ("", "") for t in zn[-1]] if zn else [("", "")] * 2)
        F.append(dict(datum=d, vyrez=f, kraj=q[0], den=q[1], sloupec=s, stav=stav, stred=v[0], sirka=v[1], puvodni_stred=pu[0], puvodni_sirka=pu[1], opraveny_stred=v[0] or op[0], opravena_sirka=v[1] or op[1], text_a=va[1] if va else "", text_b=vb[1] if vb else ""))
M = []; necit = celkem = shod = vse = 0; kd = {}
smer = lambda r, c, s: "Z" if re.sub(r"[^A-Z]", "", str(r.get(c) or "").upper()) in ("Z", "Y", "CALM") or str(r.get(s) or "").strip() == "0" else bod(str(r.get(c) or ""))
for f in sorted(x for x in klic if x[0] == "m"):
    t = {}
    for k in "AB":
        t[k] = {}
        for r in nac(k, f)["rows"]:
            s = stanice(r["station"]); celkem += 1; necit += s == "?"
            if s not in (None, "?"): t[k][s] = r
    for s in sorted(set(t["A"]) | set(t["B"])):
        a, b = t["A"].get(s, {}), t["B"].get(s, {}); u, v = smer(a, "dir", "force"), smer(b, "dir", "force"); x, y = smer(a, "xdir", "xforce"), smer(b, "xdir", "xforce")
        if str(a.get("dir") or "") + str(b.get("dir") or "") != "": vse += 1; shod += u == v
        g = u if u == v and isinstance(u, float) else ""; M.append(dict(datum=klic[f], stanice=s, smer=g, xsmer=x if x == y and isinstance(x, float) else ""))
        for q in ZAKLAD:
            if s in KRAJE[q]: kd.setdefault((f, q), []).append(g != "")
if necit > .02 * celkem: raise SystemExit(f"nečitelná jména stanic: {necit} z {celkem}")
for jm, R in (("predpoved.csv", F), ("skutecnost.csv", M)):
    with (D / jm).open("w", newline="") as o: w = csv.DictWriter(o, R[0]); w.writeheader(); w.writerows(R)
L = [r for r in F if r["den"] == 1]; dobra = [r for r in L if r["stav"] == "ok"]; po = [r for r in L if r["stav"] in ("ok", "barva")]
with (D / "clovek.csv").open("w", newline="") as o:      # člověk doplní sloupec precteno; text přepisů tu záměrně není
    w = csv.writer(o); w.writerow(["vyrez", "kraj", "sloupec", "precteno"]); w.writerows([r["vyrez"], r["kraj"], r["sloupec"], ""] for r in sorted(random.Random(100).sample(po, min(100, len(po))), key=lambda r: r["vyrez"]))
(D / "k-pohledu.txt").write_text("\n".join(pohled) + "\n")
m = dict(levych=len(L), L1=sum(r["stav"] not in ("spor",) for r in L) / len(L), L2=len(dobra) / len(L), stavy={s: sum(r["stav"] == s for r in L) for s in sorted({r["stav"] for r in L})}, jen_nadpis=spatne_dny,
         L4_smer=shod / vse, L4_kraje=sum(sum(x) >= 2 for x in kd.values()) / len(kd), necitelnych_stanic=necit, listu_k_pohledu=len(pohled))
(D / "meze.json").write_text(json.dumps(m, ensure_ascii=False, indent=1)); print(json.dumps(m, ensure_ascii=False, indent=1))
