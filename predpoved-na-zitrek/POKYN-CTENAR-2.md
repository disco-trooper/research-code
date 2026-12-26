# Pokyn pro druhé čtení v ostrém běhu

Pracuješ sám, bez pomocníků. Čteš staré tištěné předpovědi počasí z obrázků a zapisuješ, zda předpovídají srážky na zítřek. Číslo dávky (třeba D001) nebo více dávek dostaneš v zadání.

**Složka:** `predpoved-na-zitrek` (tato složka)

**Smíš otevřít jen** tento pokyn, `PRAVIDLA-CTENI.md`, soubory svých dávek (třeba `data/plny/davky/D001.tsv`) a obrázky v něm uvedené. Neotvírej `kod/`, `vysledky/`, plány, soubory `.txt` u obrázků ani nic jiného v `data/`. Nepoužívej program na rozpoznání textu. Nehledej, jaké počasí opravdu bylo, a nepočítej, zda se předpovědi vyplnily.

**Dávka** má 30 listů. Řádek obsahuje datum listu, den, na který se ptáme (`zitra`), a cestu k levému a pravému sloupci. Text začíná vlevo pod nadpisem FORECAST TILL 8 P. M. a často pokračuje vpravo přes kresbu mapy. Vždy otevři oba obrázky. Drobný řádek si zvětši výřezem do dočasné složky.

**Výstup:** `data/plny/cteni2/D001.tsv`, sloupce oddělené tabulátorem, první řádek je hlavička. Osm řádků na list v pořadí WAS, MD, NJ, EPA, ENY, WNY, VA, OH.

```
den	oblast	stupen	citace
18990101	WAS	0	fair to-night and Monday
18990101	OH	1	Monday probably showers in northern portion
```

- `stupen` je 0, 1, 2, 9 nebo `-` podle pravidel.
- `citace` je doslovný kus věty o počasí na zítřek, nejvýš asi 15 slov.

**Kde se ve zkoušce chybovalo nejčastěji**
1. Déšť jen „to-night“ nebo „this afternoon“ se na zítřek nepočítá.
2. Déšť v části státu, kde město neleží, je 0. Podívej se do tabulky v pravidlech pokaždé, ne zpaměti.
3. Citace patřila jinému státu. Ověř jméno na začátku odstavce.

Zapisuj po pěti listech, ať jde navázat. Na konci dávky zkontroluj 240 řádků a hlavičku.

**Víc dávek za sebou.** Čti je v zadaném pořadí a každou piš do vlastního souboru. Další začni, až je předchozí celá zapsaná. Před každou dávkou znovu otevři `PRAVIDLA-CTENI.md`. Najdeš-li svůj výstup rozepsaný, pokračuj prvním chybějícím listem a hotové řádky neměň. Cizí výstupy neotvírej.

**Na konci** hlas: dávky, počet listů, počet `-` a `9`, začátek a konec práce, odchylky.

**Třetí čtení** (jen když je v zadání): obrázky `data/plny/archy/arch*.png`, nad každým výřezem je datum, oblast a zítřek. Zapiš jeden řádek na výřez do `data/plny/cteni3/<arch>.tsv` ve stejném tvaru. **Není-li na výřezu celý odstavec uvedené oblasti, přečti pole z celého listu** (`data/plny/vyrezy/<den>-a.jpg` a `-b.jpg`). Pole ze seznamů `data/plny/archy/cele-*.tsv` přečti také z celých listů. Seznamů může být víc, výstup pojmenuj stejně jako seznam, třeba `data/plny/cteni3/cele-0001.tsv`. Do `cteni2/` se nedívej.
