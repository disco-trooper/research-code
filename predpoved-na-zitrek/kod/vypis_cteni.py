"""Uloží všechna tři čtení a konečný stupeň do vysledky/cteni-ostre.csv.gz a vypíše jejich popis. S deštěm nic nespojuje."""
import collections, csv, gzip, io
from davky import Z, listy, program, tsv, kontrolni
from ostry import konecne
if __name__ == "__main__":
    ob = dict(listy(31)); A = program(ob); B = tsv("cteni2"); C = tsv("cteni3"); F = konecne(A, B, C); kon = kontrolni(A, B, ob); t = lambda x: "" if x is None else x
    s = io.StringIO(); w = csv.writer(s, lineterminator="\n"); w.writerow("obdobi den oblast program druhe treti konecne kontrolni".split())
    for k in sorted(A): w.writerow([ob[k[0]], *k, t(A[k][0]), t(B[k]), ("-" if C[k] is None else C[k]) if k in C else "", t(F[k]), int(k in kon)])
    with open(Z / "vysledky/cteni-ostre.csv.gz", "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", mtime=0) as g: g.write(s.getvalue().encode())
    for o in "12":
        K = [k for k in A if ob[k[0]] == o]; n = collections.Counter(F[k] for k in K); m = len(K) - n[None]; sp = [k for k in K if k in C and k not in kon]
        print("období", o, "polí", len(K), "chybí %", round(100*n[None]/len(K), 2), "stupně 0/1/2 %", [round(100*n[i]/m, 1) for i in (0, 1, 2)], "sporných", len(sp), "třetí dalo za pravdu programu", sum(C[k] is not None and C[k] == A[k][0] for k in sp), "modelu", sum(C[k] is not None and C[k] == B[k] for k in sp), "nikomu", sum(C[k] is None or C[k] not in (A[k][0], B[k]) for k in sp))
