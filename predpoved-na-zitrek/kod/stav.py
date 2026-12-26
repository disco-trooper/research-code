"""Stav ostrého čtení, bez deště. stav.py: hotová kola, dávky a chyby v souborech druhého čtení.
stav.py treti: totéž pro balíčky třetího čtení. stav.py podil K: podíl polí, která přečetlo jen jedno z prvních dvou čtení. stav.py clovek odpovedi.csv K: 100 polí člověka proti konečnému čtení (O5)."""
import collections, csv, glob, json, os, sys
from davky import P, Z, OBL, hotov, listy, program, tsv
def radky(f): return list(csv.DictReader(open(f, encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE))
if __name__ == "__main__":
    if sys.argv[1:2] == ["podil"]:
        ob = dict(listy(int(sys.argv[2]))); A = program(ob); B = tsv("cteni2")
        for o in "12": k = [x for x in A if ob[x[0]] == o]; print("období", o, "polí", len(k), "jen jedno čtení", round(100*sum((A[x][0] is None) != (B.get(x) is None) for x in k)/len(k), 1), "%, žádné", round(100*sum(A[x][0] is None and B.get(x) is None for x in k)/len(k), 1), "%")
    elif sys.argv[1:2] == ["clovek"]:
        from ostry import konecne
        klic = json.load(open(Z / "data/clovek/klic.json")); o = {x["c"]: x["dest"] for x in csv.DictReader(open(sys.argv[2]))}; ob = dict(listy(int(sys.argv[3]))); F = konecne(program({k["den"] for k in klic if k["den"] in ob}), tsv("cteni2"), tsv("cteni3"))
        ma = [k for k in klic if F.get((k["den"], k["oblast"])) is not None]; ch = [k for k in ma if o.get(str(k["c"])) != ("ano" if F[k["den"], k["oblast"]] > 0 else "ne")]
        print("porovnáno", len(ma), "ze 100, chyb včetně nerozhodnutých", len(ch), "| O5", "nelze rozhodnout, část listů není v tomto rozsahu" if any(k["den"] not in ob for k in klic) else "splněna" if len(ch) <= 3 else "NESPLNĚNA"); [print(k, F[k["den"], k["oblast"]], o.get(str(k["c"]))) for k in ch]
    else:
        treti = sys.argv[1:2] == ["treti"]; kola = collections.defaultdict(list)
        for r in csv.DictReader(open(Z / "poradi.csv")): kola[int(r["kolo"])].append(hotov(r["den"].replace("-", "")))
        cele = next((k - 1 for k in sorted(kola) if not all(kola[k])), 31); print("listů s textem", sum(map(sum, kola.values())), "z 10545, celá kola 1 až", cele)
        st = collections.defaultdict(list)
        for f in sorted(glob.glob(str(P / ("balicky/T*.tsv" if treti else "davky/D*.tsv")))):
            d = os.path.basename(f)[:-4]; g = P / f"{'cteni3' if treti else 'cteni2'}/{d}.tsv"; ma = {(r["den"], r["oblast"]) for r in radky(f)} if treti else {(r["den"], o) for r in radky(f) for o in OBL}
            if not g.exists(): st["volné"].append(d); continue
            try: v = [(r["den"].strip(), r["oblast"].strip()) for r in radky(g)]; spatne = [r for r in radky(g) if (r["stupen"] or "").strip() not in ("0", "1", "2", "9", "-")]
            except (KeyError, AttributeError) as e: st["VADNÉ"].append(f"{d} hlavička nebo sloupce {e}"); continue
            if len(v) != len(set(v)) or set(v) - ma or spatne: st["VADNÉ"].append(f"{d} dvakrát {len(v)-len(set(v))}, cizí {len(set(v)-ma)}, stupeň {len(spatne)}")
            else: st["hotové" if set(v) == ma else "rozepsané"].append(d if set(v) == ma else f"{d} {len(v)}/{len(ma)}")
        for k, v in st.items(): print(k, len(v), " ".join(v))
