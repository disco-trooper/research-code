"""Čtení A: období 1 = program u nesporných polí a moje čtení z obrázku u sporných; období 2 = všechna pole z obrázku (kontrola nevyšla pod 3 %). Vypíše chybovost kontrol a použitelnost listů."""
import json, csv, collections, pathlib, datetime as dt
Z = pathlib.Path(__file__).resolve().parent.parent
def yn(x): return None if x in (None, 9) else x > 0
def nacti():
    S = json.load(open(Z / "data/stroj.json")); moje = {}
    for k in (1, 2, 3):
        A = json.load(open(Z / f"data/archy-{k}.json")); m = {int(l.split()[0]): l.split()[1:] for l in open(Z / f"data/moje-{k}.txt")}
        for x in A["klic"]:
            assert len(m[x["c"]]) == len(x["pole"]), (k, x)
            for (o, t), g in zip(x["pole"], m[x["c"]]):
                if g != "X": moje[x["den"], o] = (int(g), t, k)
    f = Z / "data/moje-cele.json"
    if f.exists():
        for d, v in json.load(open(f)).items():
            for o, g in v.items(): moje[d, o] = (g, "C", 0)
    return S, moje, set(A["mimo"])
def ctenia():
    S, moje, mimo = nacti(); A = {}; los = {r["den"].replace("-", ""): r["obdobi"] for r in csv.DictReader(open(Z / "losovani.csv"))}
    for d, v in S.items():
        for o, sp in v["sporne"].items():
            p = v["cista"][o][0]; r = moje.get((d, o))
            A[d, o] = (r[0], "oko") if r and (r[1] != "K" or sp or los[d] == "2") else (p, "stroj") if not sp else (None, "chybí")
    return A, S, moje, mimo
if __name__ == "__main__":
    A, S, moje, mimo = ctenia(); los = {r["den"].replace("-", ""): r for r in csv.DictReader(open(Z / "losovani.csv"))}; C = collections.Counter()
    for (d, o), (g, t, k) in moje.items():
        if t == "K" and k == 2:
            p = S[d]["cista"][o][0]; b = los[d]["obdobi"]; C[b, "kontrola 2"] += 1; C[b, "chyba ano/ne"] += yn(p) != yn(g); C[b, "chyba stupně"] += p != g
            if p != g: print(d, o, p, g, S[d]["cista"][o][3])
    vse = [(yn(S[d]["cista"][o][0]) != yn(g)) for (d, o), (g, t, k) in moje.items() if los[d]["obdobi"] == "2" and t == "K" and k >= 2 and not S[d]["sporne"][o]]
    print("období 2, všechna nesporná pole mimo první kontrolu: chyb programu v ano/ne", sum(vse), "z", len(vse))
    print(dict(C)); print("chybí přečíst", [k for k, v in A.items() if v[1] == "chybí" and k[0] not in mimo])
    for b in "12":
        ds = [d for d in los if los[d]["obdobi"] == b]; pop = [d for d in ds if d not in mimo]
        n = {d: sum(A.get((d, o), (None,))[0] in (0, 1, 2) for o in "WAS MD NJ EPA ENY WNY VA OH".split()) for d in ds}
        pol = [A[d, o] for d in pop if d in S for o in S[d]["sporne"]]
        print(f"období {b}: dnů {len(ds)}, mimo {len(ds)-len(pop)}, použitelných {sum(n[d]>=7 for d in pop)}/{len(pop)}, se všemi osmi {sum(n[d]==8 for d in pop)}, včetně nedělí {sum(n[d]>=7 for d in ds)}/{len(ds)}; stupně", collections.Counter(x[0] for x in pol), collections.Counter(x[1] for x in pol))
        print("   nepoužitelné:", [(d, n[d]) for d in pop if n[d] < 7])
