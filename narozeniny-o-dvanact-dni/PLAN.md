# Narozeniny posunuté o 12 dní: plán (verze 1, 24. 12. 2026)

Zapsáno a commitnuto před otevřením dat zkoušky. Předem jsem četl jen návrh, posudek, návod knihovny k poli 548, úvodní stránky zdrojů a jejich robots.txt. Spočítal jsem jen pravděpodobnosti k pravidlům níže, bez dat.

## Otázka
Kolik lidí z Pobaltí má v německém národním katalogu (GND) datum narození podle starého kalendáře, aniž to katalog přizná?

[Návod knihovny](https://wiki.dnb.de/download/attachments/50759357/548.pdf) (5. 3. 2026) žádá gregoriánská data, jiná se mají přepočítat a původní lze připsat do poznámky. Juliánský kalendář výslovně nejmenuje.

## Zdroje
- **Katalog:** záznam GND z rozhraní Německé národní knihovny (formát MARC, pole 548 s poznámkou `$v`, poznámky 667–680, zdroje 670). Záloha: lobid.org.
- **Správné datum:** [BBLD](https://bbld.de), slovník baltských osobností. Stojí na tištěném slovníku z roku 1970 a adresa stránky obsahuje číslo GND.
- **Druhý svědek:** [EEVA](https://utlib.ut.ee/eeva) (Tartu) a ruská encyklopedie.
- **Seznam osob:** Wikidata (číslo BBLD, rok narození a úmrtí, místo narození). Data dnů z Wikidat se nepoužijí, část jich pochází z GND.

## Výběr
1. Osoba s číslem BBLD ve tvaru čísla GND, narozená 1700–1917, zemřelá.
2. BBLD uvádí celé datum narození **v obou kalendářích**, nebo výslovně označené jako staré („a. St.“). Neoznačené datum se nepoužije, nedomýšlí se.
3. Posun mezi kalendáři odpovídá století: 11 dnů do 28. 2. 1800, pak 12, od 1. 3. 1900 13 (starého kalendáře). Kde dvojice v BBLD nesedí, osoba vypadne a započte se do chyb zdroje.
4. GND má celé datum narození. Každý záznam dostane právě jednu skupinu:
   - **obě data:** víc různých celých dat narození;
   - **přiznané:** jedno datum a kdekoli v poznámkách zmínka o kalendáři (julian., gregor., a. St., n. St., alter Stil, Kalender, st. st.) nebo druhé datum narození;
   - **tiché:** jedno datum, žádná zmínka.

## Hlavní test: jediný
Ve skupině **tiché** je **H = podíl osob, u nichž se datum GND rovná starému datu z BBLD**. Jmenovatel tvoří všechny tiché záznamy, i ty s jiným datem. 95% interval podle Wilsona.

| 95% interval H | Závěr |
|---|---|
| celý nad 5 % | hodně: tichých starých dat je víc než jedno z dvaceti |
| celý pod 5 % | málo: data lze s touto výhradou používat |
| jinak | nerozhodnuto |

Hranice 5 % je věcná volba: chyba u jednoho z dvaceti už mění rozhodnutí, zda data před použitím opravovat. Přiznaná a dvojí data se uvedou vedle, do H nevstupují. Dál se zvlášť, bez vlivu na závěr, uvede 18. a 19. století a záznamy, které jako zdroj uvádějí BBLD.

## Falešné testy
- **F1, jiné posuny:** datum GND se od nového data liší o posun, který v daném století neplatí (8 až 16 dnů kromě správného), nebo o správný počet dnů opačným směrem. Má být skoro nula. V ostrém běhu se průměr na jeden falešný posun uvede vedle H.
- **F2, cizina:** lidé z BBLD narození mimo Ruskou říši (Německo, Švédsko, Dánsko…). Datum GND nemá být posunuté proti BBLD o 11 až 13 dnů.
- **F3, století:** dvojice v BBLD musí mít posun podle století. To ověřuje zdroj, ne katalog.

## Nejsilnější jiné vysvětlení
1. **Katalogizátor věrně opsal knihu, která kalendář neuvedla.** H pak měří zdroje knihovny, ne její práci. Zveřejnit lze jen „datum je staré“, ne „kdo chyboval“.
2. **Chybuje BBLD, nebo opsal datum z GND.** Údaj o kalendáři ale GND obvykle nemá, takže označené datum z něj opsat nejde. Zkouška to ověří proti EEVA a proti snímkům tisku z roku 1970, který je starší než GND. Mohl by nastat i opak: GND opsala BBLD. To H neruší, jen vysvětluje.

## Nezávislé potvrzení (až po ostrém běhu)
Všechny údajné tiché chyby, nejvýš 100 náhodně, a stejně velký vzorek ostatních se smíchají a ověří v EEVA, encyklopedii nebo matrice bez pohledu na zařazení. Nález platí, jen když druhý zdroj potvrdí aspoň 90 % chyb. Mimo Pobaltí ho má zopakovat jiný vzorek (ruská encyklopedie) a francouzský katalog BnF.

## Co závěr nesmí říct
- Nic o všech lidech z Ruska ani o celém GND, jen o osobách z BBLD s označeným datem.
- Nic o vině knihovny ani o úmyslu.
- Nic o jednotlivých lidech; jména se ve zprávě neuvádějí.
- „Tiché“ znamená jen, že záznam poznámku nemá.

## Podmínky užití dat
- GND a Wikidata jsou volná díla (CC0). robots.txt knihovny přístup k záznamům nezakazuje.
- BBLD robots.txt nemá (404) a licenci neuvádí. Beru jen datum a zdroj, texty se nešíří a do gitu nejdou. **Celý BBLD stahovat až po rozhodnutí majitele**, případně po dotazu vydavateli.
- Jeden proud, pauza aspoň 2 s. Blokované weby se strojem nečtou.

## Zkouška
Náhodné pořadí osob (semínko 20261224), prvních 200 stránek BBLD a jejich záznamů GND. Když nestačí jmenovatel některého pravidla, pokračuje se v tomtéž pořadí nejvýš do 300. Pro F2 zvlášť až 60 osob z ciziny. Osoby ze zkoušky zůstanou v ostrém běhu, protože jejich výsledek nikdo neuvidí.

**Zakrytí:** kód u hlavní skupiny nikdy nerozliší „nové“ a „staré“ datum. Sloučí je do jediné třídy „jedno z obou“ a vypíše jen ji, „jiné“ a falešné posuny. Datum GND a BBLD téže osoby se nikdy nezobrazí vedle sebe; poznámky GND čtu s číslicemi nahrazenými znakem #. Případný únik se přizná.

## Pravidla POKRAČOVAT / ZASTAVIT
Po commitu se nemění. POKRAČOVAT jen při splnění všech. „Náhoda“ je, jak často by neprošla bezvadná studie s uvedenou skutečnou chybovostí. U procent se vždy dovolí aspoň 2 případy, aby nerozhodl jediný.

| # | Podmínka | Proč taková mez | Náhoda |
|---|---|---|---|
| P1 | Očekávaný počet tichých záznamů v ostrém běhu (velikost seznamu × podíl ve zkoušce) aspoň **300** | Při 300 se skutečný podíl 10 % vykáže v 93 % případů a podíl 1 % se vyloučí v 99 %. Při 200 už jen v 79 a 86 %. | 3 %, když je jich ve skutečnosti 450 ze 4 000 |
| P2 | Záznam GND s poznámkami se podaří získat aspoň u **95 %** osob | Bez poznámek nejde tichá chyba oddělit od přiznané. | pod 1 % (skutečný výpadek 1 %) |
| P3 | Program čte datum BBLD správně: ručně 40 stránek, nejvýš **2** chyby | Víc než 5 % chyb čtení by bylo tolik co hledaný podíl. | 1 % (skutečně 1 %) |
| P4 | F3: posun podle století nesedí nejvýš u **5 %** dvojic; aspoň 40 dvojic | Špatná dvojice by vydávala nové datum za staré. | pod 1 % (1 % překlepů) |
| P5 | BBLD a EEVA se o 10 až 13 dnů rozcházejí nejvýš u **2 z 30** osob (při jiném počtu nejvýš 7 %, aspoň 20 osob) | Častější spor o kalendář znamená, že „pravda“ není pravda. Zdroj s 15 % sporů projde jen v 15 %. | 2 % (skutečně 2 %) |
| P6 | Snímek tisku z roku 1970 dává totéž datum a kalendář jako BBLD, nejvýš **2 neshody z 20** | Důkaz, že označení nepochází z GND. Zdroj s 20 % neshod projde ve 21 %. | pod 1 % (skutečně 2 %) |
| P7 | Ruční čtení zakrytých poznámek najde nejvýš **2 %** přehlédnutých přiznání (aspoň 2 případy) a na aspoň 10 známých přiznaných záznamech je program pozná aspoň v **90 %** | Přehlédnuté přiznání by se počítalo jako tichá chyba; 2 % jsou pod polovinou hranice 5 %. | 1–4 % |
| P8 | F1: falešné posuny dohromady nejvýš u **5 %** tichých záznamů | Pak na jeden falešný posun připadá pod 0,5 % a náhodná shoda H neovlivní. | pod 1 % (skutečně 1 %) |
| P9 | F2: posun o 11 až 13 dnů u ciziny nejvýš u **5 %** (dovoleny 2 případy), aspoň 25 osob | Častější posun by znamenal jiný důvod než kalendář. | pod 1 % (skutečně 1 %) |
| P10 | „Jiné“ datum (ani nové, ani staré) nejvýš u **25 %** | Víc značí špatně spojené osoby nebo šum. | pod 1 % (skutečně 12 %) |
| P11 | Hlavní kód na umělých datech vrátí vložený počet starých dat přesně a chyby čtení ani přiznaná data do H nepustí | Správnost výpočtu nemá mít toleranci. | 0 % |
| P12 | Podmínky webů strojové čtení nezakazují a ostrý běh trvá nejvýš 24 hodin | Šetrný běh na jednom počítači. | 0 % |

Bezvadnou studii by aspoň jedno pravidlo zastavilo zhruba v 10 až 15 % případů.

## Zámek
`kod/hlavni.py` se bez souboru `SCHVALENO` v `narozeniny-12-dni/` nespustí. Ostrý běh schvaluje majitel.
