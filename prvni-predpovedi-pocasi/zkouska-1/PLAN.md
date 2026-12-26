# Byl první předpovídač počasí tak špatný? Plán (verze 1, 24. 12. 2026)

Zapsáno a commitnuto před otevřením listů. Předem jsem četl návrh, posudek, části zprávy komise z roku 1866 a seznam měsíců v katalogu. Zpráva obsahuje jednu předpověď i se skutečností (4. 12. 1861); ta se do výpočtu nedostane.

## Otázka
Předpovídal Robert FitzRoy směr větru na zítřek lépe, než dokázalo jednoduché pravidlo z údajů, které měl ráno na stole?

## Předchůdci
[Zpráva komise 1866](https://www.galton.org/books/1866-Board-of-Trade/galton-1866-met-board-marked-up-ocr.pdf), body 21–24: v roce **1864** úřad porovnal denní předpovědi směru a síly se skutečností pro všechna místa a čtyři měsíce (vytištěno jen Scarborough, sněmovní tisk 200/1864). V roce **1866** komise sestavila srovnání síly za rok 1865. Srovnávací pravidlo neměl nikdo. [Burton 1989](https://oro.open.ac.uk/57039/) přepočítal jen výstrahy před bouří.

## Data a podmínky užití
- [Denní listy Met Office](https://digital.nmla.metoffice.gov.uk/SO_8b73c30c-dd68-462a-8046-596fb60ef9be/), v katalogu Open Government Licence: užití volné s uvedením zdroje. robots.txt stránky povoluje. Web má kontrolu prohlížeče, proto jen ručně v okně, s pauzami.
- Ostrý běh: srpen 1861 až 30. 4. 1865 (FitzRoyova smrt). Květen 1865 až konec předpovědí zvlášť, mimo hlavní test.
- [Weather Rescue](https://zenodo.org/records/5940391), CC BY 4.0: přepsaný tlak.

## Hlavní test: jediný
Pro každý kraj a den: **podíl stanic, jejichž směr v 8 hodin ráno příštího dne leží ve výseči předpovědi.** Převod textu určuje [PRAVIDLA-TEXTU.md](PRAVIDLA-TEXTU.md).

Tři soupeři, vždy se **stejně širokou výsečí** jako FitzRoy v témže kraji a dnu:
1. **Setrvalost:** střed je průměrný směr stanic kraje dnes v 8 hodin.
2. **Obvyklý vítr:** střed, který v daném měsíci a kraji zachytí nejvíc měření v ostatních letech.
3. **Kombinace:** vážený průměr obou směrů; jedna společná váha (0; 0,1; …; 1) se volí jen z ostatních let.

**δ = podíl FitzRoye − podíl kombinace**, průměr krajů v rámci dne, pak průměr dnů. Kombinace je soupeř hlavního testu, protože první dva jsou její krajní případy. Chyba: bootstrap po týdnech, 2 000 opakování, oboustranný test 5 %.

| Výsledek | Závěr |
|---|---|
| p ≤ 0,05, δ > 0 | FitzRoy uměl víc než jednoduché pravidlo |
| p ≤ 0,05, δ < 0 | jednoduché pravidlo bylo lepší |
| p > 0,05 a 90% interval celý v ±5 bodech | prakticky stejné |
| jinak | nerozhodnuto |

Vedlejší, závěr nemění: každý soupeř zvlášť; **směr při největší síle od minulé zprávy**, bodovaný stejně a samostatně; síla; druhý den; kraje; roky; citlivosti z pravidel.

## Falešné testy
- **F1:** všem měřením jednoho listu se přičte stejný náhodný úhel. Nikdo pak nemůže nic umět a δ musí být 0. Ověří, že stejná šířka je opravdu spravedlivá.
- **F2 (až v ostrém běhu):** předpovědi přehozené mezi dny téhož měsíce v jiném roce. FitzRoy nesmí porazit obvyklý vítr.

## Nejsilnější jiné vysvětlení
FitzRoy psal obvyklé západní větry. Proto soupeři 2 a 3. Druhé: předpověď platí pro kraj a celý den, měření pro stanici a jednu hodinu. Obě strany proto mají stejná měření a směr při největší síle se vykáže zvlášť. Třetí: změny formuláře a krajů; proto výsledky po letech.

## Nezávislé potvrzení
Směr větru spočítaný z rozdílů tlaku mezi stanicemi (Weather Rescue). Potvrzeno, když δ vyjde se stejným znaménkem a p ≤ 0,05. Jiný přístroj, ale stejná síť. Ve zkoušce jen pokrytí let.

## Co závěr nesmí říct
Nic o výstrahách před bouří, o dešti, o užitečnosti pro námořníky ani o tom, zda komise měla službu zrušit. Neúspěch u 8. hodiny ranní neznamená neúspěch pro celý den. „Prakticky stejné“ není „bezcenné“.

## Zkouška a zakrytí
- 20 listů z 10 měsíců, vylosováno (semínko 20261224), bez tří měsíců otevřených v návrhu a posudku: 9/1861, 10/1861, 6/1862, 11/1862, 2/1863, 5/1863, 11/1864, 12/1864, 4/1865, 5/1866. V měsíci dva listy: v první a druhé polovině souboru, místa podle vylosovaných zlomků 0,393 a 0,853; 0,291 a 0,660; 0,347 a 0,618; 0,275 a 0,550; 0,339 a 0,830; 0,412 a 0,751; 0,429 a 0,643; 0,104 a 0,679; 0,102 a 0,800; 0,065 a 0,677. Strana bez listu: nejbližší další.
- **Listy nejsou po sobě, takže úspěšnost z nich nejde spočítat.** Navíc se list rozřízne: předpověď a skutečnost čtou oddělené průchody bez data a s náhodným číslem. Souvislost předpovědi s větrem téhož listu se také nepočítá.
- Přepis A: Claude Opus 5.6. Přepis B: model jiné firmy (GPT-6 Luna). Rozhodčí ve vzorku čte obraz dřív, než přepisy uvidí.

## Pravidla (po commitu se nemění)

| # | Podmínka pro POKRAČOVAT | Proč tato mez | Náhodné zastavení dobré studie |
|---|---|---|---|
| P1 | Aspoň 16 z 20 listů je čitelných a má předpověď výslovně na zítřek | pod 80 % by zbylo málo dvojic po sobě jdoucích dnů | 0,2 % (skutečnost 95 %) |
| P2 | Shoda A a B po převodu na výseč aspoň 90 % polí předpovědi | mez návrhu; víc chyb by setřelo rozdíl velikosti δ | 1,6 % (skutečná shoda 95 %), 10 % (93 %) |
| P3 | Shoda A a B u ranního směru aspoň 90 % stanic | totéž pro skutečnost a soupeře | 1,1 % (95 %) |
| P4 | Kde se A a B shodnou, nejvýš 3 chyby v 60 náhodných polích (30 předpověď, 30 skutečnost) | shodu nikdo neopravuje, takže chyby v ní zůstanou; 5 % je stejně velké jako hledaný rozdíl | 3,2 % (skutečná chybovost 2 %) |
| P5 | Použitelný směr aspoň v 70 % polí předpovědi | mez návrhu; jinak by výsledek platil jen pro výběr | 0,7 % (skutečnost 80 %) |
| P6 | Medián šířky výseče po rozšíření nejvýš 180° | při půlkruhu se trefí skoro každý | asi 0 (posudek: 90° před rozšířením) |
| P7 | Aspoň 80 % krajů a dnů má nejméně dvě stanice s ranním směrem | podíl z jedné stanice je jen ano/ne | 1,1 % (skutečnost 90 %) |
| P8 | F1: \|δ\| nejvýš 0,5 bodu | desetina hledaného rozdílu | asi 0, průměr z tisíců otočení |
| P9 | Nejmenší zachytitelný rozdíl (síla 80 %) do 6 bodů | posudek čeká 4–5; větší chyba by nerozlišila běžné rozdíly mezi jednoduchými pravidly | nenáhodné, závisí na počtu dvojic |
| P10 | Umělá data s vloženým rozdílem 0 a 8 bodů: zkreslení do 1 bodu, 95% interval kryje 92–98 % z 500 pokusů | větší vada by měnila závěr | 0,2 %; kód smím jednou opravit |
| P11 | Ruční práce na celý soubor do 120 hodin | asi tři týdny práce jednoho člověka, víc výsledek nestojí | nenáhodné |

Nesplněno P1–P7, P9 nebo P11: **ZASTAVIT.** P8 nebo P10: jedna oprava kódu, pak ZASTAVIT. Celkem náhoda zastaví dobrou studii asi v **8 %** případů. Pravděpodobnosti P2, P3, P5 a P7 počítají s podobností polí na jednom listu (korelace 0,1; u P7 0,2).

Není-li sloupec největší síly aspoň na polovině listů, vypadne z vedlejších výsledků; verdikt to nemění. Dokončí se i zbylá pravidla, aby bylo jasné, co selhalo. Ostrý běh vyžaduje souhlas majitele v souboru `vysledky/SCHVALENO.txt`.
