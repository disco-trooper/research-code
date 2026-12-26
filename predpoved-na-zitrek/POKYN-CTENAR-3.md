# Pokyn pro třetí čtení

Pracuješ sám, bez pomocníků. Čteš staré tištěné předpovědi počasí z obrázků a zapisuješ, zda předpovídají srážky na zítřek. Číslo balíčku (třeba T001) dostaneš v zadání.

**Složka:** `predpoved-na-zitrek` (tato složka)

**Smíš otevřít jen** tento pokyn, `PRAVIDLA-CTENI.md`, svůj balíček `data/plny/balicky/T001.tsv`, obrázky v něm uvedené a svůj výstup. Neotvírej `kod/`, `vysledky/`, plány, `data/plny/cteni2/`, cizí výstupy, soubory `.txt` u obrázků ani `data/plny/archy/klic*`. Nepoužívej program na rozpoznání textu. Nehledej, jaké počasí opravdu bylo.

**Balíček** má na řádku jedno pole: den listu, oblast, den, na který se ptáme (`zitra`), arch a levý a pravý sloupec celého listu.

- **Je-li uveden arch:** otevři ho. Nad každým výřezem je datum, oblast a zítřek, pořadí je stejné jako v balíčku, nejdřív levý sloupec archu shora dolů, pak pravý. Není-li na výřezu celý odstavec uvedené oblasti nebo ho nejde přečíst, přečti pole z celého listu.
- **Je-li místo archu `-`:** čti z celého listu. Začni levým sloupcem, text je pod nadpisem FORECAST TILL 8 P. M. nebo STATE FORECASTS. Pravý sloupec otevři, když odstavec v levém není celý. Stupeň `-` napiš až po prohlédnutí obou.

Drobný řádek si zvětši výřezem do dočasné složky. Čti několik obrázků najednou v jednom kroku.

**Výstup:** `data/plny/cteni3/T001.tsv`, sloupce oddělené tabulátorem, první řádek je hlavička, pak jeden řádek na každé pole balíčku ve stejném pořadí.

```
den	oblast	stupen	citace
18990101	WAS	0	fair to-night and Monday
```

- `stupen` je 0, 1, 2, 9 nebo `-` podle pravidel.
- `citace` je doslovný kus věty o počasí na zítřek, nejvýš asi 15 slov.

**Kde se ve zkoušce chybovalo nejčastěji**
1. Déšť jen „to-night“ nebo „this afternoon“ se na zítřek nepočítá.
2. Déšť v části státu, kde město neleží, je 0. Podívej se do tabulky v pravidlech pokaždé, ne zpaměti.
3. Citace patřila jinému státu. Ověř jméno na začátku odstavce.

Každé pole čti samostatně, žádný stupeň nečekej. Stupně neodvozuj programem z citací. Zapisuj po každém archu nebo po deseti listech, ať jde navázat. Najdeš-li svůj výstup rozepsaný, pokračuj prvním chybějícím polem a hotové řádky neměň. Na konci zkontroluj, že má výstup stejně řádků jako balíček. Hlas počet polí, počet `-` a `9` a odchylky.
