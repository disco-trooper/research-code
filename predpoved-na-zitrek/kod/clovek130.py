"""Slepá kontrola člověkem: k původním 100 polím přidá 30 sporných, 15 z každého období, kde dva modely Claude přehlasovaly program, a všech 130 zamíchá.
Původní klíč klic.json se nemění. Sporná pole mají vlastní klíč klic-sporna.json, pořadí je v poradi-130.json.
clovek130.py                        vytvoří data/clovek/kontrola.html (původní zůstane jako kontrola-100.html)
clovek130.py vyhodnot odpovedi.csv  rozdělí odpovědi: odpovedi-100.csv v původním číslování pro clovek.py a stav.py, 30 sporných vyhodnotí tady, zvlášť a bez meze"""
import base64, csv, gzip, io, json, random, re, sys
from PIL import Image
from rapidfuzz import fuzz
from clovek import JM
from davky import P, V, Z, zitra
from pravidla import radky, zaznamy
K = Z / "data/clovek"
def misto(d, o, citace):
    """(strana, y0, y1) odstavce; když ho program nenašel, řádky nejpodobnější citaci druhého čtení a okolí"""
    for p in ("vis", "barva"):
        for s in "ab":
            mi = {}; zaznamy(radky(V / f"{d}-{s}.{p}.txt", s == "a"), mi)
            if o in mi: return s, mi[o][0], mi[o][1]
    nej = (0,); jm = JM[o].split(" (")[0]
    for p in ("vis", "barva"):
        for s in "ab":
            r = radky(V / f"{d}-{s}.{p}.txt", s == "a")
            for i in range(len(r)):
                for n in (1, 2, 3): t = " ".join(x[4] for x in r[i:i+n]); nej = max(nej, (fuzz.ratio(citace, t) + fuzz.partial_ratio(citace, t) + 3 * max(0, fuzz.partial_ratio(jm, ok := " ".join(x[4] for x in r[max(0, i-2):i+n])) - 70) - 200 * bool(re.search("General Forecast|outlook|Valley", ok)), s, r[max(0, i-3)][0] - .01, r[min(len(r), i+n+2) - 1][0] + .025))
    return nej[1:]
if __name__ == "__main__":
    if sys.argv[1:2] == ["vyhodnot"]:
        o = {x["c"]: x["dest"] for x in csv.DictReader(open(sys.argv[2]))}; por = json.load(open(K / "poradi-130.json")); sp = {k["c"]: k for k in json.load(open(K / "klic-sporna.json"))}
        with open("odpovedi-100.csv", "w") as f: print("c,dest", file=f); [print(c, o.get(str(n), ""), sep=",", file=f) for n, (z, c) in enumerate(por, 1) if z == "puvodni"]
        ma = [(n, sp[c], o.get(str(n), "")) for n, (z, c) in enumerate(por, 1) if z == "sporne"]; zle = [x for x in ma if x[2] in ("ano", "ne") and (x[2] == "ano") != (x[1]["konecne"] > 0)]; nic = [x[0] for x in ma if x[2] not in ("ano", "ne")]
        print("sporná pole: chyb", len(zle), "ze", len(ma), "| nerozhodnutá", nic, "| mez O5 se jich netýká"); [print(*x) for x in zle]; print("původních 100 je v odpovedi-100.csv, dál: clovek.py vyhodnot odpovedi-100.csv a stav.py clovek odpovedi-100.csv 31"); raise SystemExit
    st = K / "kontrola-100.html"; assert not (K / "poradi-130.json").exists(), "už vytvořeno"
    if not st.exists(): (K / "kontrola.html").rename(st)
    h = st.read_text(); zac = h.index("<fieldset>"); kon = h.rindex("</fieldset>") + len("</fieldset>"); kusy = {("puvodni", int(re.search(r'name="(\d+)"', x)[1])): x for x in re.findall(r"<fieldset>.*?</fieldset>", h[zac:kon], re.S)}; assert len(kusy) == 100
    cit = {(r["den"], r["oblast"]): r["citace"] for f in sorted((P / "cteni2").glob("D*.tsv")) for r in csv.DictReader(open(f, encoding="utf8"), delimiter="\t", quoting=csv.QUOTE_NONE)}
    R = [r for r in csv.DictReader(gzip.open(Z / "vysledky/cteni-ostre.csv.gz", "rt")) if r["program"] != r["konecne"] and r["druhe"] == r["treti"] == r["konecne"] and r["konecne"] in ("0", "1", "2") and r["kontrolni"] == "0"]
    r = random.Random(20261229); los = [x for o in "12" for x in r.sample([q for q in R if q["obdobi"] == o], 15)]; r.shuffle(los); klic = []
    for c, x in enumerate(los, 1):
        d, o = x["den"], x["oblast"]; s, y0, y1 = misto(d, o, cit[d, o]); im = Image.open(V / f"{d}-{s}.jpg"); W, H = im.size; im = im.crop((0, max(0, int(y0*H) - 6), W, min(H, int(y1*H) + 8))); f = io.BytesIO(); im.save(f, "JPEG", quality=75); klic.append(dict(c=c, den=d, oblast=o, konecne=int(x["konecne"])))
        kusy["sporne", c] = f'<fieldset><legend>0. <b>{JM[o]}</b>, zítra je <b>{zitra(d)}</b></legend><img src="data:image/jpeg;base64,{base64.b64encode(f.getvalue()).decode()}"><br>' + "".join(f'<label><input type="radio" name="0" value="{w}"> {w}</label> ' for w in ("ano", "ne", "nejde přečíst")) + "</fieldset>"
    por = list(kusy); r.shuffle(por); telo = "".join(re.sub(r'name="\d+"', f'name="{n}"', re.sub(r"<legend>\d+\.", f"<legend>{n}.", kusy[k])) for n, k in enumerate(por, 1))
    hlava, pata = h[:zac].replace("100 polí", "130 polí"), h[kon:].replace("i<=100", "i<=130"); assert "130" in hlava and "130" in pata
    (K / "kontrola.html").write_text(hlava + telo + pata); json.dump(klic, open(K / "klic-sporna.json", "w")); json.dump(por, open(K / "poradi-130.json", "w")); print("sporných ve výběru", len(R), "polí celkem", len(por))
