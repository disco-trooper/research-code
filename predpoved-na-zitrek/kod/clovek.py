"""Slepá kontrola člověkem (mez M3): 100 náhodných polí zkoušky, kde se čtení A a B shodla v „déšť ano/ne“, 50 z každého období.
Vytvoří jeden soubor HTML s výřezy a tlačítky; odpovědi se stáhnou jako CSV. Vyhodnocení: clovek.py vyhodnot odpovedi.csv"""
import base64, csv, datetime as dt, glob, io, json, random, sys
from PIL import Image
from pravidla import radky, zaznamy
from vysledekA import ctenia, yn, Z
from shoda import nactiB, porovnej
JM = dict(WAS="District of Columbia (Washington)", MD="Maryland (Baltimore)", NJ="New Jersey (Atlantic City)", EPA="Eastern Pennsylvania (Filadelfie)", ENY="Eastern New York (New York)", WNY="Western New York (Buffalo)", VA="Virginia (Lynchburg, západ státu)", OH="Ohio (Cleveland, sever u jezera)")
if __name__ == "__main__":
    A, S, moje, mimo = ctenia(); los = {r["id"]: r for r in csv.DictReader(open(Z / "losovani.csv"))}
    v = [x for x in porovnej(A, nactiB(sorted(glob.glob(str(Z / "data/cteni2/B-*.tsv")))), los, mimo) if yn(x[4]) == yn(x[5])]; r = random.Random(20261227); K = Z / "data/clovek"; K.mkdir(exist_ok=True)
    if sys.argv[1:2] == ["vyhodnot"]:
        klic = json.load(open(K / "klic.json")); o = {x["c"]: x["dest"] for x in csv.DictReader(open(sys.argv[2]))}
        ch = [k for k in klic if o.get(str(k["c"])) in ("ano", "ne") and (o[str(k["c"])] == "ano") != (k["a"] > 0)]; ne = [k["c"] for k in klic if o.get(str(k["c"])) not in ("ano", "ne")]
        print("chyb", len(ch), "ze 100, nerozhodnutých", ne, "(počítají se jako chyba) | O5", "splněna" if len(ch) + len(ne) <= 3 else "NESPLNĚNA"); [print(k) for k in ch]; raise SystemExit
    r.shuffle(v); kusy, klic, n = [], [], {"1": 0, "2": 0}
    for ob, i, d, o, a, b, cit in v:
        if n[ob] >= 50: continue
        for s in "ab":
            mi = {}
            for p in ("barva", "vis"): zaznamy(radky(Z / f"data/vyrezy/{d}-{s}.{p}.txt", s == "a"), mi)
            if o in mi: break
        else: continue
        y0, y1, x0, x1 = mi[o]; im = Image.open(Z / f"data/vyrezy/{d}-{s}.jpg"); W, H = im.size; im = im.crop((0, max(0, int(y0*H) - 6), W, min(H, int(y1*H) + 8))); f = io.BytesIO(); im.save(f, "JPEG", quality=75)
        n[ob] += 1; kusy.append((d, o, base64.b64encode(f.getvalue()).decode())); klic.append(dict(den=d, oblast=o, a=a, b=b))
    p = list(range(100)); r.shuffle(p); dny = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split(); h = []
    for c, j in enumerate(p, 1):
        d, o, x = kusy[j]; klic[j]["c"] = c; e = dt.date(int(d[:4]), int(d[4:6]), int(d[6:]))
        h.append(f'<fieldset><legend>{c}. <b>{JM[o]}</b>, zítra je <b>{dny[(e.weekday()+1)%7]}</b></legend><img src="data:image/jpeg;base64,{x}"><br>' + "".join(f'<label><input type="radio" name="{c}" value="{w}"> {w}</label> ' for w in ("ano", "ne", "nejde přečíst")) + "</fieldset>")
    json.dump(klic, open(K / "klic.json", "w"))
    open(K / "kontrola.html", "w").write('<!doctype html><meta charset="utf-8"><title>Slepá kontrola 100 polí</title><style>body{font:16px sans-serif;max-width:900px;margin:auto}img{max-width:100%}fieldset{margin:14px 0}label{margin-right:24px}</style><h1>Předpovídá text na zítřek srážky?</h1><p>Čtěte jen odstavec uvedeného státu. <b>Ano</b> i při „probably“, „possibly“, „threatening“, „clearing“ nebo „to-night or“ zítřek. Noc po zítřku se nepočítá. Prší-li jen v části státu, platí ta, kde leží město v závorce: Baltimore střed, sever a východ; Atlantic City jih, východ a pobřeží; Filadelfie jih a východ; New York jih a pobřeží; Buffalo západ a jezera; Lynchburg západ, střed a vnitrozemí; Cleveland sever a jezero. Není-li to jasné, <b>ano</b>.</p><form>' + "".join(h) + '''</form><button onclick="let o='c,dest\\n';for(let i=1;i<=100;i++){let x=document.querySelector('input[name=\\''+i+'\\']:checked');o+=i+','+(x?x.value:'')+'\\n'}let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([o]));a.download='odpovedi.csv';a.click()">Stáhnout odpovědi</button>''')
    print(len(kusy), "polí", K / "kontrola.html")
