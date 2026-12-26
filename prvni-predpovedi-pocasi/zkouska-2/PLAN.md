# Byl první předpovídač počasí tak špatný? Plán, verze 2 (25. 12. 2026)

Zapsáno a commitnuto před stažením nových listů. Verze 1 je v commitu 930b5e5, její zkouška skončila verdiktem ZASTAVIT ([ZKOUSKA.md](vysledky/ZKOUSKA.md)). Majitel schválil **jeden** nový pokus. Padne-li i teď některá mez, je konec.

## Co se nemění
Otázka, předchůdci, tři soupeři, jediný hlavní test, tabulka závěrů, falešné testy, nezávislé potvrzení, nejsilnější jiná vysvětlení, co závěr nesmí říct a **všechny číselné meze** platí podle verze 1. Stručně:

- **Hlavní test:** podíl stanic kraje, jejichž směr v 8 ráno příštího dne leží ve výseči předpovědi; δ = FitzRoy − kombinace setrvalosti a obvyklého větru se stejně širokou výsečí. Chyba po týdnech, oboustranně 5 %, „prakticky stejné“ při 90% intervalu v ±5 bodech.
- **Vedlejší:** soupeři zvlášť, směr při největší síle od minulé zprávy zvlášť, síla, druhý den, kraje, roky.
- **Předchůdci:** srovnání úřadu z roku 1864 a komise z roku 1866 ([zpráva](https://www.galton.org/books/1866-Board-of-Trade/galton-1866-met-board-marked-up-ocr.pdf), body 21–24), bez srovnávacího pravidla.
- **Data:** [listy Met Office](https://digital.nmla.metoffice.gov.uk/SO_8b73c30c-dd68-462a-8046-596fb60ef9be/), Open Government Licence; jen ve viditelném okně prohlížeče, po jednom souboru, s pauzami.

## Co se mění a proč

| Změna | Důvod ze starých dvaceti listů |
|---|---|
| Druhý přepisovač | GPT-6 Luna zaměňoval N a W; shoda s ním byla 43 % |
| Losují se jen dny, kdy předpověď vychází (pondělí až sobota mimo Velký pátek a 25. 12.) | tři z dvaceti listů byly neděle bez předpovědi |
| Pravidla čtení [v2] v [PRAVIDLA-TEXTU.md](PRAVIDLA-TEXTU.md) | „Similar“, „till next report“, čísla místo směrů, hřbet, červené opravy |
| **Rok 1861 mimo hlavní období;** začíná 1. 1. 1862 | za dva měsíce se nadpis formuláře čtyřikrát změnil, levý sloupec popisoval minulý den, předpověď byla společná pro dva dny a chyběl kraj Střed. Nejde o stejný výrobek. Ubude asi 5 ze 45 měsíců |

## Výběr druhého přepisovače
Vybíralo se **jen na dvaceti starých listech**. Mírou byla shoda s přepisem A; sporná místa jsem porovnal s obrazem. GPT-6.2 Sol současné předplatné nenabízí.

| Kandidát | Výsledek na starých listech |
|---|---|
| GPT-6 Luna, vyšší úsilí | stále zaměňuje směry |
| Gemini 4 Hydrogen, Gemini Helium, Gemini 4 Neon nad celým výřezem | 41, 41 a 44 z 56 polí na pěti nejtěžších listech |
| Gemini 4 Carbon | třikrát nedokončil odpověď |
| Gemini 4 Hydrogen, sloupce zvlášť a zvětšené | ranní směr 374 z 376 |
| **Gemini 4 Neon (střední úsilí), sloupce zvlášť a zvětšené** | **ranní směr 376 z 376; výseč 128 ze 137, bez roku 1861 117 ze 121 (97 %)** |

**Vybrán Gemini 4 Neon** (firma Google, první přepis je od Anthropicu). Pět těžkých listů četl po poslední úpravě zadání znovu, proto je 97 % nadsazené.

**Zadání i model jsou zmrazené tímto commitem** (`kod/prepis2.py`). Přepis A zůstává Claude Opus 5.6 nad celým výřezem; jeho zadání se mění jen o nová pravidla čtení.

## Nových 20 listů
Vylosováno (semínko 2026122402) z měsíců, které nikdo neotevřel. V každém měsíci jeden den do 14. a jeden od 15., aspoň 7 dní od sebe:

8. a 16. 4. 1862 · 6. a 25. 9. 1862 · 6. a 27. 10. 1862 · 12. a 24. 9. 1863 · 3. a 28. 10. 1863 · 4. a 27. 11. 1863 · 10. a 26. 2. 1864 · 4. a 21. 10. 1864 · 3. a 17. 1. 1865 · 14. a 27. 2. 1866

Chybí-li list nebo na něm předpověď, bere se nejbližší pozdější den téhož měsíce s předpovědí. Pro P1 se ale počítá původní list jako nesplněný, pokud existuje a předpověď nemá. Přelepený list, který jde na jiné straně souboru číst celý, je v pořádku.

## Postup a zakrytí
1. List se rozřízne na měření a předpověď, dostane náhodná čísla bez data. Oba přepisy běží odděleně, každý výřez v nové konverzaci bez přístupu k jiným souborům.
2. Dva dny po sobě v losu nejsou, takže úspěšnost nejde spočítat. Předpověď a skutečnost žádný program nespojí. Podobnost předpovědi s ranním větrem téhož listu se také nepočítá.
3. **P4:** z polí, kde se A a B shodnou, se vylosuje 30 předpovědí a 30 směrů. Claude Fable 5.2 přečte celé výřezy v nové konverzaci a o přepisech neví. Kde se liší, rozhodnou dva soudci podle bodu 4. Pole je **bez chyby jen tehdy, když oba soudci dají za pravdu shodnému čtení.**
4. **Sporná místa:** dva soudci v nové konverzaci (Claude Fable 5.2 a Gemini 4 Hydrogen) dostanou obraz a obě znění v náhodném pořadí. Nevědí, čí jsou. Kde se soudci shodnou, je místo vyřešené strojem; jinak ho musí vidět člověk. **Do P2 a P3 se rozhodnutí soudců nepočítá.** Tam platí jen původní shoda A a B.

## Pravidla (stejné meze jako ve verzi 1)

| # | Podmínka pro POKRAČOVAT | Proč tato mez | Náhodné zastavení dobré studie |
|---|---|---|---|
| P1 | Aspoň 16 z 20 listů je čitelných a má předpověď na zítřek (nadpis podle bodu 15) | jinak zbude málo dvojic dnů | 0,2 % (skutečnost 95 %) |
| P2 | Shoda A a B po převodu na výseč aspoň 90 % polí | víc chyb setře hledaný rozdíl | 1,6 % (skutečná shoda 95 %), 10 % (93 %) |
| P3 | Shoda A a B u ranního směru aspoň 90 % stanic | totéž pro skutečnost a soupeře | 1,1 % (95 %) |
| P4 | Nejvýš 3 chyby v 60 polích, kde se A a B shodly | shodu nikdo neopravuje | 3,2 % (skutečná chybovost 2 %); omyl soudce ji zvyšuje |
| P5 | Použitelný směr aspoň v 70 % polí, horší z přepisů | jinak platí jen pro výběr | 0,7 % (skutečnost 80 %) |
| P6 | Medián šířky výseče nejvýš 180° | půlkruh trefí skoro každý | asi 0 |
| P7 | Aspoň 80 % krajů a dnů má dvě stanice se směrem | jedna stanice dá jen ano/ne | 1,1 % (skutečnost 90 %) |
| P8 | Otočené směry: \|δ\| nejvýš 0,5 bodu | desetina hledaného rozdílu | asi 0 |
| P9 | Nejmenší zachytitelný rozdíl do 6 bodů | posudek čeká 4–5 | nenáhodné |
| P10 | Umělá data, vloženo 0 a 8 bodů: zkreslení do 1 bodu, krytí 92–98 % z 500 pokusů | větší vada mění závěr | 0,2 % |
| P11 | Ruční práce na celý soubor do 120 hodin | víc výsledek nestojí | nenáhodné |

**Nesplněno cokoli: ZASTAVIT a konec.** Jediná výjimka z verze 1 zůstává: vada kódu u P8 nebo P10 se smí jednou opravit. Pole = kraj a sloupec předpovědi; chybí-li v jednom přepisu, je to neshoda. Zjevná chyba programu při rozboru textu se smí opravit, ale ve zprávě bude číslo před opravou i po ní a **rozhoduje číslo před opravou**. Dobrou studii zastaví náhoda asi v 8 % případů, při skutečné shodě výsečí 93 % asi v 16 %.

**Upřímný odhad předem:** na nových listech čekám shodu výsečí 88–95 %. Že projdou všechna pravidla, dávám asi 60 %.

Ostrý běh vyžaduje souhlas majitele v souboru `vysledky/SCHVALENO.txt` a tato zkouška ho nespouští.
