"""T2: moje čtení 60 polí proti konečnému čtení. Spouští se až po zapsání t2_moje_cteni.csv."""
import csv, gzip, json, sys, pathlib
K, L = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); Z = pathlib.Path(__file__).parent
F = {(r["den"], r["oblast"]): r for r in csv.DictReader(gzip.open(K / "vysledky/cteni-ostre.csv.gz", "rt"))}; los = json.load(open(L / "los.json")); m = {int(r["c"]): r for r in csv.DictReader(open(Z / "t2_moje_cteni.csv"))}; n = {o: [0, 0, 0] for o in "12"}
for i, (o, d, ob) in enumerate(los, 1):
    r, x = F[d, ob], m[i]; a, b = int(x["stupen"]), int(r["konecne"]); p = r["program"]; n[o][0] += (a > 0) != (b > 0); n[o][1] += a != b; n[o][2] += p != "" and p != "9" and (int(p) > 0) != (a > 0)
    if a != b: print(i, d, ob, "já", a, "konečné", b, "program", p, "|", x["poznamka"])
print("z 30 v období: chyb ano/ne, jiný stupeň, program v ano/ne vedle", n)
