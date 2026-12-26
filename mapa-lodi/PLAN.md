# Plán zkoušky: Dánsko a Řecko

Zapsáno 25. 12. 2026, **před výpočtem jakéhokoli dopadu**. Chyba je nahlášená: [PyPSA/pypsa-eur 2506](https://github.com/PyPSA/pypsa-eur/issues/2506). Každá pozdější změna plánu patří do oddílu Změny s datem a důvodem.

**Otázka.** Kolik moře a jaký možný výkon větrníků na moři vylučuje PyPSA-Eur jinde, než kde by je vyloučila mapa EMODnet, když obě mapy vyloučí stejnou plochu?

**Co už víme, a co tedy není naslepo.** Oponent spočítal podíl hodnot nad prahem mezi čtverečky s loděmi (Severní moře 45 %, Balt 68 %, Egejské moře 42 %) a skok na 36. rovnoběžce pro celý výřez. Velikost L se z toho dá zhruba čekat. Srovnání s EMODnetem po zemích nikdo z nás neviděl.

## 1. Co přebíráme z modelu

Commit `d2824381b76b30d3a2ad8049d51a3c46089752fb`, výchozí nastavení, knihovna atlite 0.8.0 (stejná jako v `pixi.lock`).

| | offwind-ac | offwind-dc | offwind-float |
|---|---|---|---|
| Hloubka | do 60 m | do 60 m | 60 až 1 000 m |
| Vzdálenost od břehu | do 30 km | nad 30 km | bez omezení |
| Natura 2000 | vyloučit | vyloučit | vyloučit |
| Lodě | nad 21 024 000 | nad 21 024 000 | nad 21 024 000 |
| Výkon | 2 MW/km² | 2 MW/km² | 2 MW/km² |

- **Moře země:** `build_offshore_shapes.py`, tedy zóny Marine Regions v12 (nízké rozlišení), typy `200NM` a `Overlapping claim`, země podle `ISO_TER1`, bez kusů pod 0,1 čtverečního stupně. Dánsko je bez Grónska a Faerských ostrovů.
- **Břeh:** kraje NUTS 3 z roku 2021 v měřítku 1 : 1 milion, zjednodušené jako v `build_nuts3_shapes.py`. Model přitom zahazuje malé ostrovy a Turecko mezi svými zeměmi nemá. Obojí ponecháváme, protože měříme model.
- **Výřez:** 12° z. d. až 42° v. d., 33° až 72° s. š.
- Tři druhy se nepřekrývají, jejich plochy se sčítají. Výkon je vždy plocha × 2 MW/km², **není to tedy druhý nezávislý výsledek**.

**Odchylky od modelu.** (a) Model počítá po oblastech kolem rozvoden, my po celé zemi. Na hranicích oblastí se může lišit okrajový čtvereček; změříme to umělým rozdělením na čtverce 50 km. (b) Vynecháváme hranice Bosny, Kosova, Moldavska a Ukrajiny; od moře obou zemí jsou dál než 30 km. (c) Vynecháváme poslední převod na mřížku počasí, který celkovou plochu země skoro nemění.

## 2. Společná mřížka

- **Mřížka:** EPSG:3035 (zachovává plochu), 200 m, počátek v násobcích 1 000 m. Čtvereček má 0,04 km².
- **Lodní mapa, hloubka, Natura:** nejbližší soused, jak to dělá atlite. Práh se použije až po převzorkování. Hodnoty se neprůměrují.
- **EMODnet:** původní mřížka je 1 km ve stejném zobrazení, každý její čtvereček tedy přesně pokryje 5 × 5 našich. Nic se nedopočítává. Nesedí-li počátek na násobky 1 000 m, výpočet se zastaví.
- **Rušnost:** průměr ročních map „všechny lodě“ 2017 až 2020, hodiny na km² za měsíc. Chybí-li v některém roce hodnota, průměr zbylých. Chybí-li ve všech, místo je mimo pokrytí. Nula je platná hodnota.

## 3. Co se spočítá

> **Hlavní číslo a význam L nahrazují změny 4 až 6.** D a K jsou už jen popis.

Země c, plochy v km², jen místa s pokrytím EMODnetu. Plochy mimo pokrytí se uvedou zvlášť.

- **W** = moře, které projde vším kromě lodí (součet tří druhů).
- **A** = část W, kterou navíc vyloučí lodní vrstva modelu.
- **E** = část W, kterou by vyloučil EMODnet. Bere se od nejrušnějších čtverečků, dokud součet za **obě země dohromady** není stejný jako součet A. Mají-li čtverečky na hranici stejnou rušnost, vezme se z každého stejný díl.

**Hlavní číslo:** D = A − E po zemích, v km², v GW a v procentech W.
Pozor: při stejné celkové ploše je D Dánska přesně opačné než D Řecka. Je to **jedno číslo, ne dvě**.

**Vedle něj, ne místo něj:** L = A / W, tedy srovnání s vypnutou lodní vrstvou. L není škoda, i správná mapa by něco vyloučila.

**Shoda míst v zemi.** V každé zemi zvlášť se vybere nejrušnější moře o ploše A té země. S je podíl A, který do něj padne. Náhoda = A / W.

**K = (S − náhoda) / (1 − náhoda).** Jednička je úplná shoda, nula náhoda, záporné číslo je horší než náhoda. Je-li A nula nebo rovno W, K se neuvádí.

**Strop.** Vadné hodnoty jsou roztroušené po 500 m a EMODnet má 1 km. Ani dokonalý výběr celých kilometrů proto nemusí dát K = 1. Uvedeme nejvyšší dosažitelné K (výběr podle skutečného podílu vyloučené plochy).

## 4. Citlivost

> **Nahrazeno změnou 9.**

1. Obě mapy po 5 km: sečtené plochy a průměrná rušnost vážená W.
2. EMODnet jen 2017 a jen 2020.
3. Práh EMODnetu určený z celého moře obou zemí, ne jen z W.
4. Pevných 5, 10 a 20 % nejrušnějšího W: S, náhoda a jejich poměr, bez verdiktu.
5. Každý ze tří druhů větrníků zvlášť.
6. Umělé rozdělení na oblasti 50 km.
7. Měřítko běžného rozdílu: K mezi EMODnetem 2017 a 2020 při stejné ploše.

Verdikt je **pevný**, když ho body 1, 2, 3 a druhá cesta nezmění. Jinak se napíše „záleží na způsobu výpočtu“ a uvedou se obě hodnoty.

## 5. Kontrola příčiny

> **Tabulku závěrů nahrazuje změna 11.**

Nahrazuje podmínku 198 z 200. Zkoušku nezastavuje, rozhoduje jen o tom, co smíme napsat.

- **Ropná vrstva:** od jihu k severu, v řádku od západu, musí začínat 1, 2, 1, 3, 1, 4, 2, 5, 3, 1, 4, 6, 7. Dále podíl z prvních 100 000 nenulových hodnot v, pro které je hodnota v − 1 v témže řádku nebo v 50 řádcích pod ním. Kontrola: totéž s hodnotou v − 1 − k, kde k je náhodné číslo 1 000 až 2 000. Popisné číslo bez hranice.
- **Skok na 36° s. š.:** podíl nenulových čtverečků nad prahem v pásech po 0,05°. Skok je rozdíl pásu 36,00–36,05 a 35,95–36,00. Srovná se se všemi sousedními pásy mezi 34,5° a 41° kromě okolí 36° (35,90–36,10). Totéž v EMODnetu: podíl čtverečků vybraných do E. Počítá se v řeckém moři; celý výřez už oponent viděl.

| Výsledek | Co napsat |
|---|---|
| Začátek řady sedí, skok 36° je větší než všechny srovnávací a EMODnet tam výjimečný není | „Vyloučení v Řecku řídí z velké části pořadová čísla.“ |
| Sedí jen začátek řady | „Mapa obsahuje pořadová čísla, jejich podíl na vyloučeném moři jsme neprokázali.“ |
| Začátek řady nesedí | Stop: jiný soubor nebo chyba čtení. |

## 6. Závěr pro každý výsledek

> **Celý oddíl nahrazuje změna 8.** Původní znění zůstává jako záznam.

Hranice platí pro K, tedy po odečtení náhody, a pro každou zemi zvlášť. Jsou to předem zvolené dohody, ne přírodní meze.

| L v zemi | K v zemi | Závěr pro zemi |
|---|---|---|
| pod 3 % | cokoli | „Vadná mapa tady strop skoro nemění.“ |
| aspoň 3 % | aspoň 0,7 | „Model vyloučil převážně rušná místa, i když ze špatného důvodu.“ |
| aspoň 3 % | 0,3 až 0,7 | „Část vyloučených míst sedí, část ne. Součet za zemi je orientační, mapa míst nespolehlivá.“ |
| aspoň 3 % | pod 0,3 | „Model tady vylučuje převážně jiná místa, než kudy podle EMODnetu jezdí nejvíc lodí.“ |

Je-li nejvyšší dosažitelné K pod 0,7, k závěru se připíše, že část neshody způsobuje hrubost map, a platí verdikt po 5 km.

| D | Závěr mezi zeměmi |
|---|---|
| v obou zemích pod 5 % W | „Rozdělení mezi Dánsko a Řecko mapa skoro nemění.“ |
| aspoň v jedné zemi 5 % W a víc | „Mapa přesouvá možný výkon mezi zeměmi“, se směrem a velikostí. |

**Co z toho plyne dál.** Mapu je potřeba vyměnit při každém výsledku. Celá Evropa má smysl, když aspoň v jedné zemi vyjde L aspoň 3 % a zároveň K pod 0,7 nebo D aspoň 5 %. Jinak stačí krátký dodatek k hlášení. Rozhoduje majitel.

## 7. Co se nesmí tvrdit

- Že se změní **cena energie**, náklady nebo podoba sítě. Celý model jsme nespustili.
- Že A nebo L je **volné moře pro větrníky**. Lodím se vyhnout musí, jen podle správné mapy.
- Že jsou **závěry cizích studií** špatné. Můžeme napsat jen, že používají stejný soubor.
- Že EMODnet je pravda nebo že stejná plocha je správné množství. Je to srovnání, ne oprava. Jeho roky 2017 až 2020 se kryjí jen s částí období mapy (2015 až 2021) a příjem signálu se může mezi Dánskem a Řeckem lišit.
- Cokoli o jiných zemích nebo o celé Evropě.
- Že jsme první. Jen „nenašli jsme“.

## 8. Dvě nezávislé cesty

| | Cesta A | Cesta B |
|---|---|---|
| Základ | atlite 0.8.0, 200 m, EPSG:3035 | středy čtverečků lodní mapy, 0,005° |
| Plocha | počet čtverečků × 0,04 km² | plocha dílku na elipsoidu podle šířky |
| Hodnoty | převzorkování GDAL | přímý výpočet indexu v poli |
| Břeh | obalová zóna 30 km | vzdálenost bodu od břehu |

Společné mají jen vstupní soubory a tvar moře a břehu.

**Shoda:** W se smí lišit nejvýš o 1 % W, A nejvýš o 1 % W, v každé zemi. Jinak se hledá chyba a výsledek se nevydá. Hranice se neuvolňuje.

## 9. Podmínky zastavení

> **Zpřísněno změnou 7.**

1. Umělé mapy nedají známý výsledek.
2. Otisk, rozsah nebo jednotky vstupu nesedí.
3. EMODnet pokrývá pod 90 % moře země nebo pod 90 % jejího W: v té zemi se nepočítá D ani K, zůstane jen L.
4. Cesty se liší víc, než dovoluje oddíl 8.

## 10. Pořadí

**První část (teď):** plán, program, umělé mapy, stažení, technické kontroly. Na skutečných datech se smí spočítat jen pokrytí a shoda cest u W, tedy **bez lodní vrstvy**. W se uvádí jen jako rozdíl cest v procentech.
**Druhá část (až na pokyn, po oponentovi):** A, E, D, L, S, K, citlivost a kontrola příčiny. Program ji bez přepínače `--povolit-dopad` nespustí.

## Změny

Všechny zapsané 25. 12. 2026 před spuštěním lodní vrstvy na skutečných datech.

1. **Lem atlite** (oddíl 8). Umělé mapy ukázaly, že atlite nahrazuje čtverečky hloubky a lodí, jejichž střed leží za hranicí moře, náhradní hodnotou. Podél pobřeží a hranic tak vzniká úzký lem s jinou dostupností. Je to vlastnost modelu, hlavní čísla ho proto ponechávají. Cesta B lem nemá. Mez 1 % se proto posuzuje proti cestě A **bez lemu**; rozdíl proti cestě s lemem se uvede vedle. Mez samotná se nemění.
2. **Citlivost 3** (oddíl 4) dává jen E a D. Pevnost verdiktu o K se proto posuzuje podle bodů 1 a 2 a cesty B, pevnost D podle bodů 1, 2 a 3 a cesty B.
3. **Citlivost 6** kvůli lemu ukáže i to, jak moc záleží na dělení země na oblasti rozvoden. Vyjde-li změna A nad 1 % W, napíše se, že přesná čísla modelu se mohou o tolik lišit.

### Po posudku oponenta (25. 12. 2026, stále před výpočtem s lodní vrstvou)

Podle posudku plánu *[Při zveřejnění vynecháno jméno souboru a větve.]*. Se všemi opravami 1 až 5 souhlasíme, přidali jsme i 6 až 8. V závorce je číslo opravy.

4. **Nové hlavní číslo (1).** D měří hlavně to, že u Dánska jezdí víc lodí. Hlavní je proto srovnání **v každé zemi zvlášť při pevném prahu EMODnetu**, stejném pro obě. Rušné moře má aspoň **3 hodiny na km² za měsíc**, zbytek je klidný.
   - **H** = jakou část rušného W model vyloučí. **F** = jakou část klidného W model vyloučí.
   - **Hlavní číslo je H − F.** Nula znamená, že mapa rušné moře od klidného nerozliší.
   - Citlivost: prahy 0,25, 1 a 10.
   - Uvede se i vyloučené klidné a propuštěné rušné moře v km².
   - D zůstává jako popis. Vedle něj D₀: totéž, kdyby se v obou zemích vyloučilo stejné procento W. Až rozdíl D − D₀ říká, zda mapa některou zemi zvýhodňuje.
5. **Kontrola s nenulovými čtverečky (2).** Pořadové číslo je jen tam, kde aspoň jednou byla loď, a takových míst je v rušném moři víc. H − F proto vyjde kladně i bez jakékoli informace v číslech. V kontrole dostane každý nenulový čtvereček země stejný díl vyloučení, aby součet byl A.
   **Přínos čísel = (H − F) − (H − F v kontrole).**
6. **Co znamená L (3).** Věta „L není škoda“ neplatí. Nová: „Při dnešním prahu je celé A nejspíš důsledkem vady. Kolik se má vyloučit správně, záleží na novém prahu.“ Nejvyšší rušnost EMODnetu v obou mořích je 35 679 h/km² za měsíc. I kdyby patřila jedinému čtverečku, dá za 74 měsíců asi 2,6 milionu hodinových hlášení, osmkrát méně než práh `[odvozeno; předpokládá jedno hlášení za hodinu, jako model]`.
7. **Skutečné zastavení (4).** Program ověří v tomto pořadí: otisky všech vstupů, začátek ropné řady, pokrytí moře i W aspoň 90 % v obou zemích, shodu cest u W i A do 1 % W (bez lemu). Teprve potom něco uloží. Při neshodě zapíše jen „STOP“ a důvod. Starý výsledek smaže hned na začátku, takže po přerušení nezůstane žádný. Nízké pokrytí v jedné zemi nově zastaví celý výpočet.
8. **Závěry určuje program (4 a návrh oponenta).** Pro každou zemi zvlášť:

   | Výsledek | Závěr |
   |---|---|
   | L pod 3 % | „Vadná mapa tady možnou plochu skoro nemění.“ |
   | L aspoň 3 %, H − F pod 0,2 | „Model nevylučuje rušné moře o mnoho častěji než klidné.“ |
   | L aspoň 3 %, H − F aspoň 0,2, přínos pod 0,1 | „Místa trochu sedí, ale jen proto, že tam vůbec byly lodě. Velikost čísel nepomáhá.“ |
   | L aspoň 3 %, H − F aspoň 0,2, přínos aspoň 0,1 | „Vyloučení zčásti sleduje provoz.“ |

   - Hranice jsou dohoda.
   - Tvoří-li rušné moře pod 1 % W, verdikt se nedává. Totéž jsme přidali pro klidné moře, protože F by stálo na pár čtverečcích. Pravidlo se netýká prvního řádku, ten na rušnosti nezávisí.
   - **Pevnost:** verdikt se zopakuje pro prahy 0,25, 1 a 10, pro každý rok 2017 až 2020 zvlášť a pro cestu B. Vyjde-li jinde jiný řádek, platí „záleží na způsobu výpočtu“. Varianta bez verdiktu (pravidlo 1 %) pevnost neruší, ale vypíše se.
   - **Další země** mají smysl, když aspoň v jedné zemi vyjde L aspoň 3 % a F aspoň 5 %. Jinak stačí krátký dodatek k hlášení.
9. **K jen jako popis (5).** Bez hranic a bez verdiktu, vždy vedle nejvyššího dosažitelného K a shody EMODnetu 2017 s rokem 2020. Verdikt po 5 km se ruší: oponent ukázal, že je přísnější, ne mírnější. Původní body citlivosti 1 (5 km), 3 a 4 (jiné volby plochy) se nepočítají, nahrazují je pevné prahy. Zůstávají druhy větrníků, oblasti 50 km a shoda let.
10. **Přerušení (6).** Každý mezivýsledek vzniká pod dočasným jménem a přejmenuje se až hotový. V názvu má otisk kódu, který ho vytvořil.
11. **Příčina (7).** Věta „vyloučení v Řecku řídí z velké části pořadová čísla“ se ruší, skok na 36° ji nedokládá. Opíráme se o změnu 6. Skok se jen popíše: „výjimečný“ je v obou mapách tehdy, když je větší než všechny srovnávací. Oponent změřil, že i bez příčiny to nastane asi v 0,8 % případů.
12. **Nuly v EMODnetu (8).** Pokrytí je vždy 100 %, prázdno ale může být zapsané jako nula. Uvádíme podíl nul ve W po letech.
