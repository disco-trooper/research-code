# Záleží u mapy sucha na tom, kdo ji kreslí? Plán (verze 2, 24. 12. 2026)

## Proč nová verze
Verzi 1 (commit `fc4604e`) zastavila zkouška (`vysledky/ZKOUSKA.md`): první jméno v souhrnu souhlasilo s podpisem na mapě jen v 53 ze 100 týdnů. Pravidlo je vyvrácené a nahrazuje ho podpis na mapě. Nový pokus schválil majitel. **Hlavní výsledek nikdo neviděl**, skutečný rozpis se s mapou nikdy nespojil.

Zapsáno a commitnuto před stažením dalších podpisů. Při psaní už znám 130 podpisů z první zkoušky včetně jejich četností podle jmen, výsledky zkoušek c)–e) se starým rozpisem a podmínky užití dat. Kolik autorů s podpisem překročí mez, nevím. **Žádná mez se nezmírnila**; nové jsou označené [+]. Měřítko, předpověď i test zůstávají.

## Otázka
Posune se mapa US Drought Monitor při střídání podepsaných autorů soustavně podle toho, kdo přebírá a kdo odchází, a to víc, než odpovídá počasí a předchozí mapě? Hodnotí se jen celkový rozptyl mezi autory. Žádný výstup neuvede odchylku ani počet služeb jednotlivce, ani pod kódem.

## Zdroje
- **Podpis:** textová vrstva PDF mapy, jen řádky pod slovem „Author:“. Týdny s jedním jménem: [souhrn XML](https://droughtmonitor.unl.edu/Summary.aspx).
- **Mapa:** podíly stupňů D0–D4 ve 48 státech ([API](https://usdmdataservices.unl.edu/)), sloučené do devíti klimatických regionů NOAA. Měřítko DSCI 0–500; bod = 1 % plochy regionu o jeden stupeň.
- **Počasí:** denní srážky a teplota [nClimGrid-Daily](https://www.ncei.noaa.gov/data/nclimgrid-daily/).
- Období 4. 1. 2000 – 24. 11. 2026, 1 404 týdnů.

## Kdo je autor
1. **Autor = jediný podpis na mapě.** Čte se u všech týdnů se dvěma a více jmény v souhrnu.
2. **Týden s jedním jménem v souhrnu:** autor je toto jméno. Kontrola na 50 nových náhodných týdnech (semínko 20261224): nejvýš 1 neshoda s podpisem, jinak ZASTAVIT [+]. Kde je podpis stažený, platí podpis.
3. **Bez podpisu, bez mapy v PDF nebo bez jména („Staff“):** autor neznámý. Ze souhrnu se nedoplňuje.
4. **Dva a více podpisů:** autor neznámý. Nevybírá se.
5. **Nečitelný podpis** (prázdný nebo poškozený text, nebo jméno, které není v žádném souhrnu z celého období): autor neznámý. Ručně se neopravuje.
6. **Různé psaní:** porovnává se příjmení bez diakritiky, titulů a přípon, malými písmeny. Seznam všech podob projdu před spojením s čímkoli. Mají-li dva lidé totéž příjmení, přidá se křestní jméno. Jiný člověk než v souhrnu téhož týdne: platí podpis a počet takových týdnů se uvede.
7. **Služba** = nepřerušená řada týdnů s týmž autorem. **Střídání** = první týden služby, když je znám autor i mapa tohoto a předchozího týdne. Neznámý týden mezi dvěma týdny téhož člověka službu pro počítání nerozdělí, aby mezery počet služeb nenafukovaly [+].

## Hlavní měřítko a jediný hlavní test (beze změny)
- **Předpověď** týdenní změny DSCI regionu z počasí, předchozí mapy a sezony; hřebenová regrese, každý tříletý úsek předpovídá model z ostatních let. Autora nezná.
- **Skok** = skutečná minus předpovězená změna v týdnu střídání. **T:** pro každého autora a region součet skoků (+ převzetí, − odchod), na druhou, dělený počtem střídání a rozptylem regionu; sečteno.
- **Přehazování:** skutečné služby si mění nositele uvnitř téhož roku a pololetí (duben–září, říjen–březen), sousedé se nesmí shodovat. Ostrý běh 9 999 přehození, jednostranně 5 %.
- **Velikost τ:** směrodatná odchylka sklonu mezi autory v bodech DSCI, s 90% intervalem. Nejmenší zajímavé τ = 2 body.
- **Potvrzení P1 (rozhoduje):** sklony ze sudých a lichých let souhlasí, 5 %. **P2 (doplněk):** 2000–2012 proti 2013+.

| Hlavní test | P1 | Závěr |
|---|---|---|
| p ≤ 0,05 | p ≤ 0,05 | na podepsaném autorovi záleží; velikost říká τ |
| p ≤ 0,05 | jinak | náznak bez potvrzení |
| p > 0,05 | – | horní mez τ pod 2 body: rozdíly jsou nejvýš malé; jinak nerozhodnuto |

Doplňky, které závěr nemění: jen týdny s jedním jménem; bez střídání, kde byl nový autor o týden dřív druhým z dvojice; průměr regionů; bez jednotýdenních služeb; F3 (týden před střídáním).

## Nejsilnější jiné vysvětlení
**Období a sezona.** Autoři slouží jen v určitých letech a ročních dobách. Dělá-li předpověď v některé sezoně nebo období soustavnou chybu, připadne tomu, kdo tehdy sloužil. Obrana:
- měří se rozdíl přebírajícího a odcházejícího v jednom týdnu a přehazuje se jen uvnitř pololetí;
- **F4 [+]:** skutečný rozpis se pustí na *vymyšlenou* mapu bez vlivu autora, ale s chybou podle kalendářního měsíce a podle pololetí (každá 1 bod v každém regionu zvlášť) a s náhodným šumem o velikosti skutečného. Falešných nálezů smí být nejvýš 8 %;
- **vazba rozpisu na měsíc [+]:** test, zda se autoři uvnitř pololetí drží určitých měsíců (jen z rozpisu). Vyjde-li p < 0,01, závěr „záleží“ navíc vyžaduje p ≤ 0,05 i při přehazování uvnitř čtvrtletí.

**Dva lidé, jeden podpis.** Od roku 2015 mapu zřejmě připravuje dvojice a podepsaný je jeden. Skok pak může patřit druhému nebo oběma. Kladný výsledek proto znamená „záleží na tom, kdo mapu podepsal“, ne „na tomto člověku“. Nulový výsledek vliv jednotlivců nevyloučí, protože dvojice je může tlumit. Zkouška spočítá, jak často byl nový podepsaný o týden dřív druhým, a citlivost zopakuje pro mapu, kde má podepsaný jen poloviční váhu a druhou polovinu náhodný kolega z téhož pololetí [+]. Tento výpočet se uvede, mez nemá.

## Zkouška bez pohledu na výsledek
**Skutečný rozpis se nikdy nespojí se skutečnou mapou.** Mapa se používá jen bez autorů, nebo s přehozeným či posunutým rozpisem.

| | Co | ZASTAVIT, když |
|---|---|---|
| a | **Čtení podpisu.** 60 náhodných nově stažených map: výřez s podpisem se převede na obrázek a přečte rozpoznáváním písma, bez textové vrstvy. Nejbližší jméno ze seznamu, nejvýš 2 odlišná písmena. | víc než 1 neshoda (nepřečtené = neshoda) |
| | **Podpis a souhrn** [+]: podepsaný patří ke jménům v souhrnu téhož týdne. | < 90 % týdnů se dvěma jmény, nebo > 1 neshoda z 50 u jednoho jména |
| b | **Úplnost.** | autor neznámý u > 5 % týdnů; mapa chybí u > 1 %; střídání < 300; **méně než 8 autorů s ≥ 40 službami** |
| c | **Rozpis a sucho předem:** objektivní ukazatele v týdnu před službou; F1 jejich změna při střídání. | některé ze dvou p < 0,01 |
| d | **Předpověď** na neviděných letech. | R² < 0,15, nebo kladné v méně než 7 z 9 regionů |
| e | **F2:** 300 rozpisů posunutých aspoň o 26 týdnů; **F4** 1 000 vymyšlených map. | falešných nálezů > 8 % v kterémkoli |
| | **Citlivost** s novým rozpisem: vložený sklon τ 0,5–5 bodů do mapy s přehozeným rozpisem, polovina rozptylu společná regionům. | τ zachycené s 80% jistotou > 2 body |

**POKRAČOVAT** jen když neplatí žádná podmínka. **Padne-li mez autorů i napodruhé, verdikt je ZASTAVIT a studie končí**; třetí pravidlo pro autora se nezkouší. Odchylky vynucené daty se zapíší do `vysledky/ZKOUSKA-2.md` a mez nezmění.

## Co studie neukáže
Kdo má pravdu (počasí není „správná“ mapa), kdo z dvojice mapu opravdu kreslil ani účinek na výplaty podpory.

## Ostrý běh
`kod/hlavni.py` bez výslovného souhlasu majitele běží jen s přehozeným rozpisem. Jména zůstanou v místní složce `data/` mimo git; zveřejní se jen souhrnná čísla.
