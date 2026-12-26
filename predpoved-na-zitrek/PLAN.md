# Zlepšila se předpověď na zítřek dřív, než přišly počítače? Plán zkoušky (25. 12. 2026)

Zapsáno a commitnuto před stažením 300 listů zkoušky. Vychází z posudku návrhu *[Při zveřejnění vynecháno jméno souboru a větve.]*, podoba C. **Úspěšnost předpovědí se ve zkoušce nikde nepočítá, ani po částech.**

## Otázka a hlavní měřítko
Uměl washingtonský úřad v letech 1926–1941 říct o zítřejším dešti víc nad jednoduché pravidlo než v letech 1896–1910?

**O kolik procent předpověď zmenší průměrnou čtvercovou chybu (Brier) jednoduchého pravidla.** Pravidlo zná měsíc a **včerejší** déšť ve městě a na čtyřech stanicích, nic z dneška. Druhý výpočet přidá stupeň předpovědi 0/1/2. Oba se nastaví uvnitř období a zkoušejí na vynechaném roce (`kod/meritko.py`). Hlavní číslo je rozdíl období 2 (srpen 1926 – červenec 1941) a období 1 (1896–1910), průměr osmi oblastí stejnou vahou.

| Výsledek ostrého běhu | Závěr |
|---|---|
| 95% interval nad nulou a odhad aspoň 3 body | zlepšila se |
| celý 90% interval uvnitř ±3 bodů | prakticky se nehnula |
| 95% interval pod nulou a odhad nejvýš −3 body | zhoršila se |
| jinak | nerozhodnuto |

Závěr musí mít stejný směr i s pouhým „déšť ano/ne“ (stupně 1 a 2 dohromady). Jinak: nerozhodnuto.

**Nejsilnější jiné vysvětlení:** nezlepšilo se umění, ale síť stanic, nebo je text jen podrobnější. První oddělit nejde, titulek proto smí říct „dřív než počítače“, ne „díky teorii“. Druhé hlídá výpočet s „ano/ne“.
**Co z výsledku neplyne:** nic o teplotě, výstrahách, jiných úřadech, delších předpovědích ani o příčině.

## Data a výběr
- **Listy:** denní mapy NOAA, 5 478 dnů v období 1 (12,4 GB) a 5 479 v období 2 (15,4 GB, 87 dnů roku 1938 chybí).
- **Los:** 150 **kalendářních dnů** z každého období, semínko 20261225, `losovani.csv`. Losuje se jen z hlavních období, protože v nich platí meze; posudek losoval z celých let 1896–1941. Chybějící soubor se počítá jako nepoužitelný list.
- **Neděle do 16. 3. 1902 jsou mimo studii.** Na 29 listech mimo vzorek jsem zjistil, že tehdy nedělní list státní předpovědi netiskl; první, který je má, je z 23. 3. 1902. Je to asi 324 dnů, 6 % období 1. Ve zkoušce se tyto dny vypíší zvlášť a uvede se i podíl se započtením.
- **Stanice** (`kod/stanice.py`, kontrola posunu dne po pětiletích, hotovo před plánem, bez předpovědí): Washington, Baltimore, Atlantic City, Filadelfie, New York, Buffalo, Lynchburg, Cleveland. Všech osm bez posunu, úplnost 100 %. Richmond a Pittsburgh posun mají, nepoužijí se.

## Čtení
Pravidla: `PRAVIDLA-CTENI.md`. List má dva výřezy s textem.
1. **Čtení A.** Z výřezu se odstraní barevný tisk. Text rozpozná knihovna Vision z očištěného i z barevného obrázku, program najde osm oblastí a dá stupeň. **Sporné pole** je to, kde se obě rozpoznání liší, oblast chybí, text je zkomolený, chybí slovo „to-night“ nebo déšť platí jen pro část státu. Sporná pole přečtu z obrázku sám (Claude Opus 5.6), bez pohledu na návrh programu.
2. **Kontrola A:** 160 náhodných nesporných polí (80 z období) přečtu z obrázku, aniž vidím stupeň programu. Při více než 3 % chyb v „ano/ne“ v některém období nesmí program v tom období rozhodovat sám. Nalezené chyby se v čtení A neopraví, aby nezlepšily shodu.
3. **Čtení B:** model jiné firmy (GPT-6 Luna) přečte všechny listy z obrázků podle stejných pravidel. Čtení A neuvidí.
4. **Člověk** naslepo 100 polí, kde se A a B shodly. To může jen majitel; do té doby je M3 nesplněná podmínka ostrého běhu.

## Meze (z posudku, nemění se)
| # | Pokračovat, jen když | Jinak |
|---|---|---|
| M1 | použitelných je aspoň 90 % listů **v každém období**; použitelný list má stupeň 0–2 aspoň v 7 z 8 oblastí | ZASTAVIT |
| M2 | A a B se v „zítra déšť ano/ne“ shodnou aspoň v 95 % polí celkem a aspoň v 90 % v každém období. Pole, které přečetl jen jeden, je neshoda | ZASTAVIT |
| M3 | člověk najde nejvýš 3 chyby ve 100 polích, kde se A a B shodly | ZASTAVIT |
| M4 | aspoň 7 z 8 oblastí má stanici bez posunu dne | splněno 8 z 8 |
| M5 | umělé předpovědi s rozdílem 0, 3 a 6 bodů: zkreslení do 1 bodu, chyba hlavního rozdílu do 1,3 bodu, i když se slovník mezi obdobími změní tak, jak ukážou podíly stupňů ve zkoušce | ZASTAVIT |
| M6 | nikdo nemá srovnatelnou řadu od doby před 1911 aspoň do 1935 | posudek nenašel; Reeda 1977 a Mullera 1944 musí otevřít majitel |

Vedle M2 se vypíše shoda zvlášť v polích, kde aspoň jedno čtení hlásí déšť, a shoda na tři stupně. Tyto dvě meze nemají, protože je posudek nestanovil.

**Síla.** Posudek: při každodenním čtení osmi oblastí je zachytitelný rozdíl 3,1–3,2 bodu, tedy chyba asi 1,1. Můj první umělý pokus před plánem (`vysledky/umela-pred-planem.json`) dal chybu 0,8 až 0,9, ale s příliš hladkými předpověďmi, proto beru 1,1. Týž pokus ukázal **riziko pro M5:** když se podíl stupně 1 mezi obdobími zvedne z 10 na 22 %, měřítko se posune o 1,3 až 1,8 bodu. Se změnou uprostřed období jen o 0,1 až 0,2.

## Co jsem viděl předem
24 vývojových listů a 29 nedělních listů mimo vzorek. Na nich vznikl program a slovník. Po stažení vzorku smím program opravit nejvýš jednou a přiznám to.
