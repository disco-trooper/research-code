# Zlepšila se předpověď na zítřek dřív, než přišly počítače? Druhý a poslední plán (26. 12. 2026)

**Vznikl po zastavení.** [První plán](PLAN.md) skončil verdiktem ZASTAVIT, protože jeho měřítko posouval sám slovník o 1,9 až 2,2 bodu ([zkouška](vysledky/ZKOUSKA.md)). Vada vyšla na umělých datech. Skutečné předpovědi s deštěm dosud nikdo nespojil. Znal jsem jen podíly opatrných slov. Když neprojde ani tento plán, třetí nebude.

**Platí ve znění [dodatku z 26. 12. 2026, 2:00](#dodatek-po-oponentuře-26-12-2026-200)**, který zpřísnil závěry a rozsah.

**Otázka, období, osm oblastí, stanice, pravidla čtení a hranice 3 bodů zůstávají.** Mění se měřítko, postup čtení a počet listů.

## Hlavní měřítko
O kolik víc se předpovídač přikláněl k dešti ve dnech, po nichž opravdu pršelo, než ve dnech se stejným měsícem a stejným včerejším deštěm, po nichž nepršelo? To je **rozlišení**.

1. Rozlišení se odhadne zvlášť pro práh „jakýkoli déšť“ a „déšť bez výhrady“. Prahy slov jsou volné v každém období, oblasti a měsíci (probit).
2. Obě hodnoty se proloží na četnost výroku, kterou **obě období opravdu používala**. Mimo ni se nic neprodlužuje.
3. Výsledek se převede na body: o kolik procent by předpověď zmenšila čtvercovou chybu jednoduchého pravidla, kdyby obě období psala „déšť“ stejně často.
4. Hlavní číslo je rozdíl období 2 (srpen 1926 – červenec 1941) a 1 (1896–1910), průměr osmi oblastí. Chyba je z vynechávání let, krát 1,05.

**Kontrola:** totéž jen z „déšť ano/ne“.

**Proč ne měřítka ze zadání.** Obě jsem vyzkoušel a slovník je posouvá. Skutečná četnost deště pro každou skupinu slov, odhadnutá mimo hodnocený rok, byla už v prvním plánu. Opraví význam slov, ne to, že víc stupňů nese víc informace. Prosté srovnání četností „déšť“ zase zahodí část opatrných výroků náhodně.

## Zkouška měřítka: stejná schopnost, jiný slovník
Posun v bodech, správně je 0 (průměr 60 pokusů, náhodná chyba asi 0,15).

| Co se mezi obdobími změní | **Hlavní** | Kontrola ano/ne | Skupiny slov | Stejná četnost |
|---|---:|---:|---:|---:|
| nic | −0,2 | −0,2 | −0,1 | 0,0 |
| **víc opatrných slov, jako ve zkoušce** | **0,1** | 0,2 | 2,1 | −2,6 |
| totéž podle oblastí | −0,1 | 0,0 | 1,8 | −3,0 |
| totéž, slabá nebo silná předpověď | −0,1; −0,2 | −0,2; −0,1 | 1,0; 2,1 | −1,3; −4,7 |
| opačně, uprostřed období, jen v teplé půlce roku | 0,0; −0,1; −0,1 | 0,1; −0,3; 0,1 | −1,6; 1,1; 0,6 | 3,1; −1,4; −3,7 |
| předpovídač se víc drží včerejška | 0,3 | 0,2 | 1,5 | −3,2 |
| silný déšť jde poznat snáz | −0,4 | −2,4 | 0,6 | −2,8 |
| déšť méně, nebo více jistý než sucho | 0,0; 0,2 | −2,6; 3,1 | 0,9; 3,7 | −2,6; −2,8 |
| šikmý šum na jednu a na druhou stranu | 0,8; 0,2 | 8,7; −4,3 | 7,3; 0,5 | −2,4; −2,1 |
| **těžké konce šumu** | **−2,3** | 0,7 | 0,9 | −6,3 |
| **„probably“ se přidává náhodně** | **−9,5** | 0,1 | −2,6 | −8,3 |

**Mez 1 bod hlavní měřítko drží všude kromě posledních dvou řádků.** Oba ho posouvají dolů, falešné zlepšení tedy ve zkoušených případech nevzniklo. Falešné zhoršení hlídá kontrola: když se obě čísla liší o víc než 3 body, závěr je nerozhodnuto.

## Závěry
Interval má 28 stupňů volnosti.

| Výsledek | Závěr |
|---|---|
| hlavní číslo a kontrola se liší o víc než 3 body | nerozhodnuto |
| 95% interval nad nulou, odhad aspoň 3 body, kontrola kladná | zlepšila se |
| celý 90% interval uvnitř ±3 bodů | prakticky se nehnula |
| 95% interval pod nulou, odhad nejvýš −3 body, kontrola záporná | zhoršila se |
| jinak | nerozhodnuto |

## Kolik listů je potřeba
Podíl z 250 umělých pokusů, slovník jako ve zkoušce.

| Dnů z měsíce (listů) | 10 (3 600) | 15 (5 394) | 20 (7 177) | **všechny (10 545)** |
|---|---:|---:|---:|---:|
| Chyba hlavního čísla v bodech | 1,9 | 1,6 | 1,4 | 1,2 |
| Skutečně 0: falešně „zlepšila“ / „zhoršila“ | 3 / 2 % | 1 / 3 % | 2 / 2 % | 1 / 0 % |
| Skutečně 0: „nehnula se“ | 3 % | 16 % | 35 % | 63 % |
| Skutečně 4 body: „zlepšila“ | 48 % | 62 % | 75 % | 79 % |
| Skutečně 5 bodů: „zlepšila“ | 68 % | 79 % | 89 % | 97 % |
| Skutečně 6 bodů: „zlepšila“ | 83 % | 92 % | 96 % | 100 % |

- **Pokrytí** 95% intervalu je 94 až 98 %.
- **Potřeba jsou všechny listy ze všech 15 + 15 let.** Teprve pak plán v 79 % případů pozná zlepšení o 4 body a ve 63 % případů umí říct, že se nic nezměnilo. Polovina listů pozná hlavně rozdíl od 5 bodů a „nehnula se“ většinou neřekne.
- **Nesplněné předpoklady při skutečné nule:** náhodné „probably“, i jen zčásti, a šikmý šum skončí vždy jako nerozhodnuto. Chyby čtení 1 a 3 % posunou číslo o −0,9 bodu, proto mez O3.

## Rozsah
Listy se berou po kolech, v každém kole jeden náhodný den z každého z 360 měsíců (`poradi.csv`).

| | Zmenšený běh | **Plný běh (doporučuji)** |
|---|---|---|
| Listy | 15 kol, 5 394 | všech 31 kol, 10 545 |
| Stažení a OCR hotové | asi 3:25 | asi 6:20 |
| Druhé čtení | 6,6 hodiny práce, čtyři čtenáři 1,7 hodiny | 13 hodin práce, čtyři čtenáři 3,3 hodiny |
| Třetí čtení a výpočet | asi půl hodiny | asi hodina |
| **Hotovo při schválení do 2:30** | **asi 4:45** | **asi 7:30** |

Časy čtení jsou z naměřené rychlosti Sonnetu, 30 listů za 2,2 minuty. **Riziko je limit předplatného:** GPT ho vyčerpal po 164 listech. Stačí-li limit jen na část, smí se rozsah uzavřít po dokončeném kole, nejdřív po patnáctém. Rozhodne se **před zobrazením výsledku** a už se nerozšiřuje. Program do té doby ukazuje jen meze a chybu.

## Čtení
1. **OCR a pravidla** (`kod/cti.py`), bez jazykového modelu.
2. **Model** čte všechny listy z obrázků podle [pokynu](POKYN-CTENAR-2.md) a první čtení nevidí. Navrhuji Claude Sonnet 5.6; Luna měla nižší shodu a na celek jí nestačí limit.
3. **Třetí čtení** (Claude Opus 5.6) dostane výřezy, kde se první dvě liší, a k nim zamíchaných 150 kontrolních polí z každého období.

Platí stupeň, na kterém se shodnou dvě čtení. Jinak pole chybí. Pravidla programu jsem po zkoušce opravil podle nalezených chyb: v období, které jsem četl celé, klesly chyby v nesporných polích z 12 na 6 ze 760.

## Meze
| # | Mez | Jinak |
|---|---|---|
| O1 | použitelných aspoň 90 % listů v každém období (7 z 8 oblastí) | ZASTAVIT |
| O2 | program a model se v „ano/ne“ shodnou aspoň v 95 % v každém období | ZASTAVIT |
| O3 | třetí čtení najde nejvýš 3 % chyb v kontrolních polích každého období | ZASTAVIT |
| O4 | předpovědi přehozené mezi roky dají v obou obdobích nejvýš 1 bod | ZASTAVIT |
| O5 | člověk naslepo najde nejvýš 3 chyby ve 100 polích zkoušky | do splnění se výsledek označí jako předběžný, při nesplnění neplatí |

O5 je původní mez M3. Nebrání výpočtu *[Při zveřejnění upraveno: původní důvod byl, že majitel v tu chvíli nebyl k dispozici.]*; člověk čte naslepo a výsledek jeho čtení neovlivní. Jestli to stačí, ať rozhodne oponent.

## Zámek
`kod/ostry.py` se bez `vysledky/SCHVALENO-2.txt` od oponenta nespustí. Nejdřív vyhodnotí meze, výsledek spočítá jednou. Na umělých předpovědích prošel celý postup včetně chyb čtení, zámku a skrytého výsledku. Stahování a OCR běží od 0:17, s deštěm nic nespojuje.

## Co z výsledku neplyne
Nic o příčině, teplotě, výstrahách ani o jiných úřadech. Lepší síť stanic se od lepšího umění neoddělí. Titulek smí znít „dřív než počítače“, ne „díky teorii“. Vedle závěru se vždy uvedou hodnoty po oblastech, kontrola a to, kolik skutečného deště přišlo po opatrných slovech.

## Dodatek po oponentuře (26. 12. 2026, 2:00)
Zapsáno před ostrým čtením i před spojením s deštěm. [Posudek](vysledky/OPONENTURA-PLANU.md): SPUSTIT PO OPRAVÁCH. Všech pět oprav přijímám, kód je přesně podle [diffu](vysledky/oprava-oponenta.diff). Kde se dodatek liší od textu výše, platí dodatek.

**1. Přísnější závěry.** Interval kontroly „ano/ne“ používá stejnou opravu chyby 1,05.

| Výsledek | Závěr |
|---|---|
| hlavní číslo a kontrola se liší o víc než 3 body | nerozhodnuto |
| 95% interval nad nulou, odhad aspoň 3 body, **90% interval kontroly celý nad nulou** | zlepšila se |
| 90% interval hlavního čísla **i kontroly** celý uvnitř ±3 bodů | prakticky se nehnula |
| 95% interval pod nulou, odhad nejvýš −3 body, **90% interval kontroly celý pod nulou** | zhoršila se |
| jinak | nerozhodnuto |

Důvod: když úřad psal „probably“ zčásti ze zvyku, stará pravidla při skutečném zlepšení o 4 body hlásila ve 38 % pokusů „nehnula se“. Nová v žádném. Cena podle oponenta: při skutečné nule klesne „nehnula se“ z 68 na 56 %, zlepšení o 4 body pozná v 69 %. Tabulka síly výše je spočítaná se starými pravidly a znovu jsem ji nepočítal.

**2. Nedočtená data.** Chybí-li jediné pole druhého nebo třetího čtení, program napíše „NEDOČTENO“ a nic nevyhodnotí.

**3. Seznam třetího čtení** má vlastní číslo a opakované spuštění ho nepřepíše.

**4. Třetí čtení:** není-li na výřezu celý odstavec uvedené oblasti, čte se pole z celého listu.

**5. Rozsah** se smí předčasně uzavřít nejdřív po **20.** kole. Rozhodnout o tom smí jen limit čtenářů nebo čas, ne vypsaná chyba. Zmenšený běh o 15 kolech tím odpadá.

**Kontrola člověkem (O5)** smí proběhnout až po výpočtu. Do té doby je výsledek předběžný a nejde do článku. Víc než 3 chyby ho ruší, nerozhodnuté pole se počítá jako chyba. Týchž 100 polí se porovná i s konečným čtením, se stejnou mezí. Otisk klíče začíná `6583de149877bc25`.

**Navíc se uvede:** Washington zvlášť vedle průměru ostatních oblastí, protože jeho předpověď části státu nejmenuje, ale bez vlastního závěru; podíl polí, která přečetlo jen jedno z prvních dvou čtení; a že společnou chybu modelů Claude odhalí jen člověk. „Nerozhodnuto“ se zveřejní s intervalem a nesmí se podat jako „nezlepšila se“.

**Závěr smí znít:** „Washingtonský úřad uměl v letech 1926–1941 říct o zítřejším dešti v osmi oblastech na východě USA víc (stejně, méně) než v letech 1896–1910.“ Nesmí tvrdit nic o celých USA ani o tom, že se zlepšili sami předpovídači.

**Čas.** Stahování stálo od 1:31 do 1:56. Podle rychlosti (1,7 až 2,5 s na list) budou listy hotové mezi 6:00 a 7:45, výsledek nejdřív asi o hodinu později. Podmínkou je, že druhé čtení poběží souběžně a limit čtenářů vydrží.

### Druhé čtení v ostrém běhu (zapsáno 26. 12. 2026 ve 2:10)
Zapsáno po přečtení prvních čtyř dávek, před spojením s deštěm. Listy čtou tři souběžní čtenáři Claude Sonnet 5.6 místo čtyř navržených, každá dávka v novém sezení a s úrovní uvažování medium. Stejný model a stejnou úroveň měli čtenáři Sonnet ve zkoušce.

**Odchylka:** dávku D001 (30 listů, 240 polí) četl týž model výjimečně s úrovní low. Dávka zůstává a znovu se nečte. Platí pro ni stejné třetí čtení a stejné meze jako pro ostatní.

### List 1904-11-20, vadný u zdroje (zapsáno 26. 12. 2026 v 6:50)
Zapsáno před spojením s deštěm a před druhým čtením tohoto listu. Soubor je v archivu useknutý: poslední ze čtyř vrstev obrázku, která jen doostřuje detaily, končí 945 tisíci nulami. Opakované stažení dalo stejný soubor.

**List se nevyřazuje.** `kod/oprav_list.py` vynechá jen vadnou vrstvu. Tři celé vrstvy dají úplnou stránku, text předpovědi je čitelný. Dál list prošel stejným programem jako ostatní a platí pro něj stejné čtení i meze. Při ověření jsem text viděl, žádné čtení jsem podle něj neupravil. Zamčené programy se neměnily, všech 13 otisků sedí. Rozsah zůstává 10 545 listů.

### Třetí čtení (zapsáno 26. 12. 2026 v 7:55)
Zapsáno po dočtení všech 354 dávek a před třetím čtením i spojením s deštěm. Druhé čtení je úplné: 10 545 listů, 84 360 polí. Mez O2 lze spočítat už teď a je splněna: program a model se v „ano/ne“ shodly v 96,8 % (období 1) a 96,3 % (období 2). Jen jedno z prvních dvou čtení má 2,9 a 3,2 % polí.

Třetí čtení dostane 7 720 polí: 7 420, kde se první dvě čtení liší nebo program odstavec nenašel, a 300 kontrolních. Z toho 5 146 je na 186 arších výřezů a 2 574 na 1 946 celých listech. Čte Claude Opus 5.6 s úrovní medium v 68 nových sezeních podle [vlastního pokynu](POKYN-CTENAR-3.md). Nečtu sám, protože jsem psal pravidla i program a znám chyby ze zkoušky.

**Upřesnění:** u celých listů čtenář začne levým sloupcem a pravý otevře, jen když odstavec v levém není celý. Čtenář neví, proč pole čte.

Záznam o otevřených souborech je u 348 z 354 dávek druhého čtení, chybí u D002 až D007, než se začal ukládat. Ukládá jen začátek každého příkazu (300 znaků). Zakázaný soubor podle něj nikdo neotevřel.

### Kontrola člověkem nahrazena modely (zapsáno 26. 12. 2026, po výsledku)
**Změna proti plánu udělaná až po výpočtu, když už byl výsledek znám.** Mez O5 žádala, aby 100 polí naslepo přečetl člověk. Majitel se rozhodl pole sám nečíst a svěřil to modelům. **O5 v původním znění tedy splněna není** a žádný člověk pole nečetl.

Místo něj přečetly všech 130 výřezů (původních 100 a 30 sporných) naslepo dva modely různých firem. Podle zadání neznaly předchozí odpovědi ani výsledek. Mez i počítání zůstaly stejné: nejvýš 3 chyby ve 100 polích, nerozhodnuté pole je chyba, sporná pole mez nemají.

| Čtenář | Původních 100 | 30 sporných |
|---|---|---|
| Claude Opus 5.6, nová instance | 1 chyba a 2 nerozhodnutá, tedy 3: prošel přesně na hraně | 0 |
| DeepSeek V4.1 Flash | 2 chyby | 0 |

Proti konečnému čtení vyjde totéž. Klíč se nezměnil (`6583de149877bc25`). Odpovědi jsou ve `vysledky/cteni-modely/`. Náhrada je slabší než člověk: druhé i třetí čtení dělal Claude, nezávislý na něm je jen DeepSeek, a omyl společný všem modelům neodhalí.
