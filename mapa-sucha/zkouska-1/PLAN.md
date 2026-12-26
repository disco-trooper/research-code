# Záleží u mapy sucha na tom, kdo ji kreslí? Plán (verze 1, 24. 12. 2026)

Zapsáno a commitnuto před stažením dat o suchu, jmen i počasí. Předem jsem četl návrh, posudek, dokumentaci služeb a podmínky užití a dotazem na hlavičky ověřil, že soubory existují. Údaje o jménech v posudku pocházejí od oponenta.

## Otázka
Posune se mapa US Drought Monitor při střídání autorů soustavně podle toho, kdo přebírá a kdo odchází, a to víc, než odpovídá počasí a předchozí mapě?

Hodnotí se jen celkový rozptyl mezi autory. Žádný výstup neuvede odchylku jednotlivce, ani pod kódem: rozpis je veřejný a kód by šel rozluštit. Srovnání pracovišť se vypouští (stálo by na dvou osobách).

## Zdroje
- **Jména:** [týdenní souhrny XML](https://droughtmonitor.unl.edu/Summary.aspx). **Podpis mapy:** textová vrstva PDF téže mapy; program z ní vezme jen řádek s autorem, obrázek se neotevírá.
- **Mapa:** podíly stupňů D0–D4 po státech z [API](https://usdmdataservices.unl.edu/), 48 států, sloučené podle plochy do devíti klimatických regionů NOAA. Měřítko DSCI, 0–500; bod = 1 % plochy regionu o jeden stupeň.
- **Počasí:** denní srážky a teplota [nClimGrid-Daily](https://www.ncei.noaa.gov/data/nclimgrid-daily/) pro tytéž regiony od roku 1990. Autor je nekreslí. Může je ale vidět, stejně jako jiné podklady.
- Období: 4. 1. 2000 až poslední týden se všemi zdroji. Týden počasí končí úterým, kterým končí i podklady mapy.

## Autor a střídání
1. Jedno jméno = hlavní autor. Dvě a více = **první uvedené**; druhé patří zřejmě autorovi map ostrovů [předpoklad, ověří zkouška a)].
2. Služba = nepřerušená řada týdnů s týmž hlavním autorem. Střídání = první týden služby, když je znám autor i mapa tohoto a předchozího týdne, vzdálených přesně 7 dnů.
3. Týden bez jména nebo bez mapy se nedoplňuje; sousední změna i střídání přes mezeru vypadnou.
4. Různé zápisy téhož jména se sjednotí před výpočtem bez pohledu na mapu.

## Hlavní měřítko a jediný hlavní test
- **Předpověď:** změna DSCI regionu za týden se předpoví z počasí (srážky a odpařování za 1, 2, 4, 13, 26 a 52 týdnů proti normálu roční doby, změny těchto ukazatelů, zásoba vody v půdě z jednoduché bilance), předchozí mapy a sezony. Hřebenová regrese, každý tříletý úsek předpovídá model naučený na ostatních letech. Autora model nezná.
- **Skok** = skutečná minus předpovězená změna v týdnu střídání, zvlášť v každém regionu. Skok má odpovídat sklonu přebírajícího minus sklonu odcházejícího. Průměrná změna za celou službu se nepoužije, protože míchá dva lidi.
- **T:** pro každého autora a region se sečtou skoky, + při převzetí, − při odchodu; čtverce součtů se vydělí počtem střídání a rozptylem regionu a sečtou. Opačné sklony v různých regionech se tak neruší.
- **Přehazování:** skutečné služby si vymění nositele uvnitř téhož roku a pololetí (duben–září, říjen–březen). Týdny střídání zůstanou a dvě sousední služby nesmí mít stejného autora. Ostrý běh: 9 999 přehození, jednostranný test 5 %.
- **Velikost:** τ = směrodatná odchylka sklonu mezi autory v bodech DSCI regionu, s 90% intervalem (z vložených rozdílů). **Nejmenší zajímavé τ = 2 body**: dva náhodní autoři se pak typicky liší asi o 3 % plochy regionu o stupeň.

## Potvrzení
- **P1 (rozhoduje):** sklony odhadnuté zvlášť ze sudých a lichých let mají souhlasit; součet součinů proti témuž přehazování, 5 %.
- **P2 (jen doplněk):** totéž pro 2000–2012 proti 2013+. Je to přísnější, ale slabé; oponent našel v obou obdobích jen deset autorů.

| Hlavní test | P1 | Závěr |
|---|---|---|
| p ≤ 0,05 | p ≤ 0,05 | na autorovi záleží; velikost říká τ |
| p ≤ 0,05 | jinak | náznak bez potvrzení |
| p > 0,05 | – | horní mez τ pod 2 body: rozdíly jsou nejvýš malé; jinak nerozhodnuto |

Doplňky, které závěr nemění: bez týdnů se dvěma jmény; bez střídání, kde byl nový autor o týden dřív druhým; čtvrtletí místo pololetí; národní součet; bez jednotýdenních služeb.

## Falešné testy
- **F1, počasí místo mapy:** tentýž test se skutečným rozpisem na týdenní změně objektivních ukazatelů. Má vyjít nula.
- **F2, posunutý rozpis:** celý rozpis se posune nejméně o 26 týdnů. Zachová se jeho stavba, ztratí vazba na mapu. Podíl p ≤ 0,05 má být kolem 5 %.
- **F3, týden před střídáním** (jen ostrý běh): tentýž rozdíl autorů na předchozím týdnu, u služeb s odcházejícím aspoň dva týdny ve službě. Nenulový výsledek ukáže na sezonu nebo druh sucha.

## Zkouška bez pohledu na výsledek
**Program zkoušky nikdy nespojí skutečný rozpis se skutečnou mapou.** Mapu používá jen (i) bez autorů, (ii) s přehozeným či posunutým rozpisem. Ani velikost skoků při střídání proti ostatním týdnům se nepočítá. Případný únik se přizná.

| | Co | ZASTAVIT, když |
|---|---|---|
| a | **Pravidlo pro hlavního autora.** 100 náhodných týdnů se dvěma jmény (všechny, je-li jich méně) a 30 s jedním; pravidlo proti jedinému podpisu na mapě téhož týdne. Není-li jediný podpis aspoň u 50 týdnů se dvěma jmény, rozhodne rozpoznání autora podle stylu textu, které samo musí na jednojmenných textech z jiných služeb uspět aspoň v 90 %. | shoda u týdnů se dvěma jmény < 90 %, nebo ji nelze ověřit |
| b | **Úplnost.** Jména, mapy, střídání, autoři. | jméno chybí u > 5 % týdnů; mapa u > 1 %; střídání < 300; méně než 8 autorů s ≥ 40 službami |
| c | **Rozpis a sucho předem.** Tentýž test na úrovni objektivních ukazatelů v týdnu před službou (podle přebírajícího) a F1. | některé ze dvou p < 0,01 |
| d | **Předpověď.** Podíl vysvětleného rozptylu (R²) týdenní změny na neviděných letech, bez rozpadu podle autora. | souhrnné R² < 0,15, nebo kladné v méně než 7 z 9 regionů |
| e | **Falešné testy a citlivost.** F2 na 300 posunutích. Vložený sklon autora s τ 0,5–5 bodů do mapy s přehozeným rozpisem; polovina rozptylu společná všem regionům, polovina vlastní. Uvede se i čistě společný a čistě regionální případ. | falešných nálezů > 8 %; nebo τ zachycené s 80% jistotou > 2 body |

**POKRAČOVAT** jen když neplatí žádná podmínka pro zastavení. Meze se po commitu neuvolňují, ani kdyby výsledek ležel těsně za nimi. Pravidlo c) zastaví studii náhodou asi ve 2 % případů. Změny postupu vynucené daty se zapíší do `vysledky/ZKOUSKA.md` jako odchylky a mez nezmění.

## Co studie neukáže
- Kdo má pravdu: počasí není „správná“ mapa a zbytek předpovědi obsahuje i podklady, které neměříme.
- Účinek na výplaty podpory: ten by vyžadoval okresy a skutečné pastevní sezony.
- Autor o návrhu jedná se stovkami odborníků. Nula tedy může znamenat i to, že rozdíly vyhladila porada.

## Ostrý běh
`kod/hlavni.py` bez výslovného souhlasu majitele běží jen s přehozeným rozpisem. Jména zůstanou v místní složce `data/` mimo git, v paměti programu jsou kódy a zveřejní se jen souhrnná čísla.
