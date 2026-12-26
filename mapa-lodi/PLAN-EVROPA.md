# Plán: všechny země modelu, které mají moře

Zapsáno 25. 12. 2026, **před výpočtem jakéhokoli dopadu mimo Dánsko a Řecko**. Program čeká na nezávislý přepočet zkoušky, na oponenta a na pokyn. Pozdější změny patří do oddílu Změny.

## 1. Co už víme

**Výsledek Dánska a Řecka známe, tento plán tedy není naslepo.** Mapa v nich vyřadila 62,0 a 54,7 % posuzovaného moře (`vysledky/VYSLEDEK.md`). Obě země dají 11 % posuzovaného moře všech 25 zemí. Proto:

- Souhrn vyjde dvakrát: za všechny země a **bez Dánska a Řecka**. Druhý je skutečně nový.
- Víme také, že podíl klidného moře silně závisí na prahu. V obou zemích dohromady je klidných 82 % vyřazeného moře při prahu 3, ale jen 15 % při prahu 0,25. Číslo se proto **nikdy neuvede bez prahu a bez rozpětí** a nemá vlastní verdikt.
- Oponent už dřív viděl podíly hodnot nad prahem v Severním moři, Baltu, Biskaji a dalších mořích. Vysoké L tam čekáme.

Pro ostatní země jsme spočítali jen moře bez lodní vrstvy, pokrytí a nuly EMODnetu.

## 2. Co se nemění

Definice, prahy, mřížka, hranice, texty závěrů i mez 1 % platí podle `PLAN.md` včetně změn 1 až 12: rušné moře od 3 h/km² za měsíc, citlivost 0,25, 1 a 10, každý rok 2017 až 2020 zvlášť, cesta B, kontrola s nenulovými čtverečky.

Nepočítá se D (přesun mezi zeměmi): u více zemí jen opakuje rozdíly L, které ukáže tabulka. Skok na 36. rovnoběžce je hotový ze zkoušky.

## 3. Které země

**25 zemí:** AL, BA, BE, BG, DE, DK, EE, ES, FI, FR, GB, GR, HR, IE, IT, LT, LV, ME, NL, NO, PL, PT, RO, SE, SI. Jsou to všechny země z výchozího nastavení modelu (commit `d2824381`), které mají v Marine Regions v12 vlastní moře. Zbylých devět moře nemá.

**Ukrajina a Moldavsko: ne.** Ve výchozím seznamu zemí nejsou. Ukrajinu navíc počítá jiný skript s jinými vstupy pro chráněná území a Moldavsko model u moře vynechává. Turecko, Rusko, Malta, Kypr a Island v modelu také nejsou.

## 4. Co bylo nutné doplnit

| Otázka | Rozhodnutí | Proč |
|---|---|---|
| Okraj mapy | 12,15° z. d. až 40,95° v. d., 32,85 až 72,15° s. š. | Přečteno z hlavičky výchozí mapy počasí modelu. Dřívější plán měl kulatá čísla. Dánska a Řecka se to netýká. Moře za okrajem model nevidí, my ho také nepočítáme (Norsko, Irsko, Británie, Španělsko, Portugalsko). |
| Součet zemí | Sčítají se km², ne procenta. | Velké země mají větší váhu: Británie a Norsko tvoří 42 % posuzovaného moře. Proto je vedle toho tabulka po zemích. |
| Přínos čísel v součtu | V kontrole má každá země svůj vlastní díl. | Jinak by se rozdíl mezi zeměmi tvářil jako informace v číslech. |
| Země bez zásahu | L = 0, první řádek tabulky závěrů. V součtu zůstává. | Vynechat ji by součet nadsadilo. |
| Posuzované moře pod 500 km² | Čísla ano, verdikt ne. V součtu zůstává. | Pravidlo 1 % by stálo na méně než pěti čtverečcích EMODnetu. Týká se Slovinska (203 km²) a Bosny (13 km²). |
| Malé moře a mez 1 % | Pod 5 000 km² celého moře má cesta B pětkrát hustší body. | Mez se neuvolňuje, zpřesňuje se výpočet. Týká se Belgie, Bosny a Slovinska. |
| Jih od 36. rovnoběžky | L se vypíše zvlášť pro jih a sever. | Nejsilnější řada tam práh nepřekročí. Celou zemi na jihu nemá žádná z 25, část Řecko, Španělsko, Itálie a Portugalsko. Jen popis. |
| EMODnet pod 90 % | Jen L, žádné srovnání. Do L součtu země patří, do klidného a rušného moře ne. Vypíše se. | Bez EMODnetu nejde srovnávat, L ho ale nepotřebuje. Změna 7 by zastavila všechny země. Teď se to netýká žádné: nejnižší je Nizozemsko s 97 %. |
| Nuly v EMODnetu nad 10 % W | U země se napíše, že EMODnet tam nejspíš lodě nevidí. | Týká se jen Bosny (56 %), která verdikt nemá. Další jsou Finsko 7,8 %, Estonsko 4,3 % a Norsko 4,0 %. |
| Černé moře, severní Norsko | Zůstávají jako ostatní. | Pokrytí mají přes 99,9 %, nul Rumunsko a Bulharsko pod 0,4 %. Horší příjem signálu tím vyloučit nejde; k výsledku se to připíše. |

Moře Bosny počítáme bez bosenského břehu, protože její hranice ve vstupech nejsou. Na posuzovanou plochu to vliv nemá, vzdálenost od břehu jen dělí mělké moře mezi dva druhy větrníků.

## 5. Hlavní čísla

**1. Kolik posuzovaného moře lodní vrstva vyřadí** (L za všech 25 zemí, v % a km²).
**2. Kolik z vyřazeného moře je podle EMODnetu klidné** při prahu 3, hned vedle rozpětí pro prahy 0,25 až 10 a podílu klidného moře v celém posuzovaném moři. Bez posledního čísla by druhé klamalo: je-li klidných 85 % moře, i náhodné vyřazování dá 85 %.

Vedle nich H, F, H − F a přínos za celek, totéž bez Dánska a Řecka a **tabulka po zemích**. Gigawatty jsou jen plocha × 2 MW/km².

## 6. Závěr pro každý výsledek

> **Doplněno změnami 1 a 3**: H − F a přínos celku jsou vážené průměry uvnitř zemí a platí pravidlo „Země se liší“.

Každá země dostane závěr podle tabulky ve změně 8 v `PLAN.md`. Pro celek platí stejné hranice:

| L celku | H − F | Přínos | Závěr za 25 zemí |
|---|---|---|---|
| pod 3 % | cokoli | cokoli | „Vadná mapa možnou plochu v modelu jako celku skoro nemění.“ Vyjmenovat země nad 3 %. |
| aspoň 3 % | pod 0,2 | cokoli | „Model jako celek nevylučuje rušné moře o mnoho častěji než klidné.“ |
| aspoň 3 % | aspoň 0,2 | pod 0,1 | „Místa trochu sedí, ale jen proto, že tam vůbec byly lodě. Velikost čísel nepomáhá.“ |
| aspoň 3 % | aspoň 0,2 | aspoň 0,1 | „Vyloučení zčásti sleduje provoz.“ |

- **Pevnost:** stejně jako u zemí. Vyjde-li při jiném prahu, roce nebo v cestě B jiný řádek, platí „záleží na způsobu výpočtu“ a uvede se, co ho změnilo.
- **Rozdíly mezi zeměmi:** uvede se nejnižší a nejvyšší L a kolik zemí dostalo který závěr. Závěr celku neplatí pro každou zemi.
- **Bez Dánska a Řecka jiný řádek než s nimi:** napíše se to hned vedle závěru.
- **L aspoň 3 % a klidné moře nad polovinou vyřazeného:** smí se napsat „většina vyřazeného moře je při prahu 3 klidná“. Ukáže-li jiný práh opak, musí to být v téže větě.

## 7. Co se nesmí tvrdit

- Nic o ceně energie, nákladech, síti ani o tom, že by model stavěl jinak. To by chtělo běh modelu (oddíl 10).
- Že vyřazené moře je volné pro větrníky.
- „Celá Evropa“. Je to 25 zemí modelu uvnitř jeho mapy.
- Že jsou cizí studie chybné, nebo o kolik se zmýlily. Mohly mít jiné nastavení.
- Že je EMODnet pravda nebo že 3 hodiny jsou správný práh.
- Že gigawatty jsou druhý výsledek.
- Že jsme první. Jen „nenašli jsme“.

## 8. Zastavení a navázání

> **Zpřísněno změnou 2.**

- **Před výpočtem:** otisky všech vstupů a začátek ropné řady. Neshoda zastaví vše.
- **U každé země:** obě cesty se u W i A smí lišit nejvýš o 1 % W. Země, která neprojde, se neuloží. Ostatní se dopočítají, ale **souhrn ani tabulka nevzniknou**, zapíše se jen „STOP“ a důvod.
- **Na konci:** Dánsko a Řecko musí vyjít stejně jako ve zkoušce (L, H, F, H − F a přínos na 0,000001). Jinak STOP. Najde-li nezávislý přepočet ve zkoušce chybu, musí se nejdřív opravit ona.
- **Navázání:** každá země se uloží hned po dopočítání. Po přerušení stačí stejný příkaz. Změna kódu všechny uložené země zneplatní.

## 9. Příprava: co je hotové

`uv run python evropa.py kontrola` proběhla, výsledek je v `kontrola_evropa.json`. Dopad se bez `--povolit-dopad` nespustí.

- **Vstupy stačí, nic většího se nestahovalo.** Z mapy počasí (6,6 GB) jsme četli jen hlavičku kvůli okraji. Z GitHubu dva soubory s kódem modelu.
- **Pokrytí EMODnetem:** posuzované moře aspoň 99,69 %, celé moře aspoň 96,95 %.
- **Dvě cesty bez lodí:** největší rozdíl je 0,51 % (Finsko), ve všech 25 zemích pod mezí 1 %.
- **Nalezená a opravená chyba:** poprvé se cesty v Norsku lišily o 4 %. Severní okraj výřezu byl rovná čára mezi dvěma vzdálenými body a ta se ve stupních a v metrické mapě liší. Po zahuštění bodů je rozdíl 0,01 %. Dánska a Řecka se to netýká, jejich plochy vyšly stejně jako dřív.
- **Umělé mapy:** prošlo všech 43 zkoušek. Nových 12 hlídá součet, navázání po přerušení, zastavení, nízké pokrytí, malé moře a zemi bez zásahu.
- **Posuzované moře celkem:** 2 441 636 km².

**Doba běhu a paměť.** Kontrola trvala 17 minut (nejdéle Norsko, 104 s), nejvýš 8,4 GB paměti. U Dánska a Řecka trval dopad dvakrát déle než kontrola. **Odhad pro všechny země: 35 až 60 minut a do 12 GB paměti**, počítá se po jedné zemi. Na disku přibudou nejvýš stovky MB, celkem zůstaneme hluboko pod 6 GB.

## 10. Co by potřeboval krátký článek navíc
*[Při zveřejnění vynecháno: úvahy o pokračování, které nejsou součástí tohoto výpočtu.]*

## Změny

Všechny zapsané 25. 12. 2026 po posudku oponenta (`OPONENTURA-PLANU.md`, druhý dodatek), **před výpočtem dopadu mimo Dánsko a Řecko**. S opravami souhlasíme.

1. **Verdikt za celek (oprava 1).** H − F ze sečtených ploch míchalo rozdíl uvnitř zemí s rozdílem mezi zeměmi a mohlo tvrdit opak toho, co platí v zemích.
   - H − F a přínos celku jsou nově **vážené průměry hodnot jednotlivých zemí**. Váha země je rušné W × klidné W / W. Platí to pro hlavní verdikt i pro všechny varianty, ze kterých se určuje pevnost. Pro jednu zemi vyjde totéž co dosud. Dřívější součet zůstává ve výpisu jen jako popis.
   - **Pravidlo „Země se liší“:** věta za celek platí, jen když tentýž hlavní verdikt mají samy země s **aspoň 75 % posuzovaného moře**. Počítá se mezi zeměmi, které verdikt mají. Jinak je závěr „Země se liší, společný závěr není.“ a za pevný se nepovažuje. Hranice 75 % je dohoda.
   - „Tentýž“ znamená stejný, jaký vyšel z průměru. Shodnou-li se země na něčem jiném než průměr, společný závěr také není.
   - Vždy se vypíše, které země mají jiný verdikt a které mají H − F záporné.
   - Má-li každá země jen rušné, nebo jen klidné moře, průměr nejde spočítat a verdikt se nedává.
2. **Otisk kódu a vstupů (oprava 2).** Bere se jednou při startu a je v názvu všeho, co se ukládá. Před každým uložením a před souhrnem program ověří, že se kód ani vstupní soubory nezměnily. Změna zastaví celý běh, země počítaná v té chvíli se neuloží. Nový běh se změněným kódem počítá všechny země od začátku. Do otisku přibyly `pricina.py` a `uv.lock`. Výřez lodní mapy, moře, břeh, ropná vrstva a rozbalený EMODnet mají v názvu otisk svého vstupu.
3. **Věta o klidném moři (oprava 3).** Kdykoli se napíše, kolik vyřazeného moře je klidné, musí v téže větě být i podíl klidného moře v celém posuzovaném moři.
4. **Místa nad hladinou (oprava 4).** Kde mapa hloubek ukazuje uvnitř moře pevninu, model místo ponechá a my také. Podíl se vypíše u každé země.
5. **Nuly v EMODnetu.** Podíl se vypíše u všech zemí, ne jen nad 10 %.

**Ověření po změnách.** Umělých zkoušek je 56 a všechny prošly. Čtyři dvojice zemí z posudku a úprava kódu za běhu na starém programu (`566249c`) selžou, na novém projdou. Kontrola vstupů proběhla znovu od začátku: posuzovaná plocha se v žádné z 25 zemí nezměnila, cesty se liší nejvýš o 0,51 % a trvalo to 13 minut. Místa nad hladinou tvoří 0,02 až 2,5 % posuzovaného moře, ve Slovinsku 5,6 % a v Bosně 48 %.
