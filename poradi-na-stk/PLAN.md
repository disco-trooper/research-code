# Rozhoduje na STK i auto před vámi? Plán (verze 1, 24. 12. 2026)

Zapsáno a commitnuto před otevřením dat zkoušky. Předem jsem četl jen dokumentaci, popis polí (XSD), licenční údaje v katalogu, návrh a posudek. Čísla o datech v posudku pocházejí od oponenta.

## Otázka
Najde technik závadu na autě častěji nebo méně často, když předchozí auto, které sám kontroloval, závadu mělo? A je tento vliv jiný než „vliv“ auta, které těsně předtím dokončil jeho kolega na téže stanici?

Rozdíl obou vlivů ukazuje na technika. Společná část ukazuje na frontu, denní dobu nebo stanici. Měří se celý vliv vlastního předchozího auta, tedy i to, že špatné auto technika zdrží. Úsudek od časového tlaku hlavní test neoddělí.

## Zdroje
- [Prohlídky vozidel STK a SME](https://istp.data.md.gov.cz/api/lkod), Ministerstvo dopravy, jeden soubor XML za den. Pole: stanice, číslo technika, začátek a konec technické části, druh a rozsah prohlídky, vozidlo, tachometr, závady.
- Data z měřicích přístrojů ze stejného katalogu: časy měření emisí jako nezávislá kontrola pořadí.
- Začátek a konec technické části má podle vyhlášky 211/2018 Sb. vznikat načtením čárového kódu technika a protokolu na lince. Zkouška ověří, zda tak data vypadají.

Období hlavního výpočtu: pondělí až pátek, 1. 1. 2022 – 31. 12. 2025. Zkouška: 60 náhodných pracovních dnů, 15 z každého roku (semínko 20261224). Z každého roku slouží 5 dnů jen k odhadu rizika a 10 dnů ke zkoušce (celkem 20 a 40). Dny zkoušky se do hlavního výpočtu nezařadí.

## Výběr
1. Pořadí technika v dni určují začátky technických částí **všech** jeho prohlídek, i opakovaných a jiných vozidel.
2. Hodnocené auto: osobní (M1), pravidelná prohlídka v plném rozsahu, známé časy, technik, stanice, stáří a nájezd.
3. **Vlastní předchozí auto**: bezprostředně předchozí prohlídka téhož technika na téže stanici, dokončená před začátkem hodnocené, nejvýš 60 minut předem.
4. **Kolegovo předchozí auto**: prohlídka jiného technika na téže stanici, která skončila jako poslední před začátkem hodnocené, nejvýš 60 minut předem.
5. Obě předchozí auta musí být také M1 v pravidelné plné prohlídce a jiná než hodnocené (podle VIN). Je-li předchůdcem opakovaná prohlídka, nepřeskakuje se; hodnocené auto vypadne.
6. Vypadne auto, které má s některým předchůdcem stejnou značku, model i měsíc první registrace (pravděpodobný vozový park).

## Hlavní test: jediný
- **Výsledek** (0/100): technik zapsal v technické části aspoň jednu závadu.
- **Vliv předchůdce**: měl předchůdce aspoň jednu závadu (0/1).
- Skutečný výsledek předchůdce se nahrazuje rizikem určeným předem (metoda instrumentální proměnné). Riziko se odhadne na oddělených dnech ze stáří, nájezdu a paliva. Důvod: přímé porovnání výsledků sousedních aut při pevných efektech technika a dne mechanicky vychází záporné, zhruba −1/počet aut za den, a bez nich zase kladné kvůli dennímu výkyvu přísnosti. Riziko z předem daných údajů tímto zkreslením netrpí; zkouška to ověří simulací.
- Jedna rovnice pro obě předchozí auta zároveň: pevné efekty technik × den, vlastní riziko hodnoceného auta (20 stejně velkých tříd), riziko podle jeho značky, palivo, půlhodina začátku.
- **δ = vliv vlastního předchozího auta − vliv kolegova předchozího auta**, v procentních bodech.
- Chyba se shlukuje podle stanice. Oboustranný test 5 %.
- **Nejmenší zajímavý účinek: ±0,5 bodu.** Zanedbatelnost: 90% interval celý ostře uvnitř ±0,5 (dva jednostranné 5% testy).

| Výsledek | Závěr |
|---|---|
| p ≤ 0,05 a 90% interval není celý uvnitř ±0,5 | předchozí auto téhož technika mění nález |
| p ≤ 0,05 a 90% interval je celý uvnitř ±0,5 | vliv existuje, ale je zanedbatelný |
| p > 0,05 a 90% interval celý uvnitř ±0,5 | vliv je zanedbatelný |
| jinak | nerozhodnuto |

„Mění“ neznamená vliv nad 0,5 bodu. Oba vlivy se uvedou i zvlášť. Pokud je δ průkazné hlavně kvůli kolegovu autu, řekne se to a o technikovi se nic netvrdí.

## Kontroly (závěr nemění)
- **Fronta:** délka hodnocené prohlídky jako samostatný výsledek; δ zvlášť pro auta po pauze aspoň 10 minut.
- **Typ aut:** bez dvojic stejné značky a modelu; bez řidičsky netypických sousedství (předchůdce mimo M1 už vypadává).
- **Opakované prohlídky:** kolik hodnocených aut kvůli nim vypadne a zda se tato auta liší rizikem.
- **Jiný výsledek:** neúspěch prohlídky; počet závad.
- **Jiný odstup:** 30 a 90 minut místo 60.
- Pořadí v technikově dni se netestuje, ranní a odpolední auta se liší (výhrada oponenta). Kouřivost jako kontrola se vypouští (týká se hlavně dieselů).

## Falešné testy
- **F1, budoucí auto:** místo předchozích aut se použije příští auto téhož technika a první auto, které po konci hodnocené prohlídky začne kolega. Rozdíl má být nula.
- **F2, vlastnost auta daná předem:** místo nálezu se jako výsledek vezme riziko podle značky hodnoceného auta (po odečtení stáří, nájezdu a paliva; v bodech nálezu). Předchozí auto ji ovlivnit nemůže. Nenulový rozdíl znamená, že technici nedostávají auta nezávisle na předchozím.
- **F3, cizí den:** předchůdci přenesení z jiného dne a jiného technika. Rozdíl má být nula a chyba odhadu se použije pro sílu testu.

## Zakrytí hlavního výsledku při zkoušce
Kód zkoušky nikdy nespojí skutečný nález hodnoceného auta se skutečným rizikem ani nálezem předchozího auta, a to vlastního ani kolegova. Používá jen (a) skutečný nález s předchůdci z jiného dne, (b) uměle vytvořený nález se skutečným pořadím, (c) skutečný nález s budoucím autem, (d) riziko podle značky se skutečným pořadím. Korelace nálezů se počítají jen mezi auty aspoň tři místa od sebe. Podíl závad podle předchozího auta se nevypisuje. Případný únik se přizná v `vysledky/ZKOUSKA.md`.

## Pravidla pro zastavení (po commitu se nemění)

| # | Podmínka | Nesplněno znamená |
|---|---|---|
| P1 | Každé z polí technik, stanice, začátek, konec, druh prohlídky chybí nejvýš u 5 % technických částí; stáří nebo nájezd nejvýš u 5 % pravidelných prohlídek M1 | ZASTAVIT |
| P2 | Čas je skutečný: překryv sousedních prohlídek téhož technika nejvýš 5 %; technická část kratší než 5 minut nejvýš u 5 % pravidelných prohlídek M1; pořadí podle emisního měření souhlasí s pořadím technické části aspoň u 90 % sousedních dvojic, kde obě auta měřil a kontroloval týž technik | ZASTAVIT |
| P3 | Číslo technika je stálé: nejvýš 1 % technikodnů má časově se překrývající práci na dvou stanicích; aspoň 80 % čísel viděných v roce aspoň v 5 dnech se objeví i v některém dni dalšího roku | ZASTAVIT |
| P4 | Očekávaná chyba δ pro celé období nejvýš 0,17 bodu (pak se při skutečné nule potvrdí zanedbatelnost asi v 80 % případů) | do 0,25 PŘEPRACOVAT, výš ZASTAVIT |
| P5 | Simulace na skutečném pořadí: zkreslení δ při vloženém 0 i 2 body nejvýš 0,10 bodu a 95% interval pokryje pravdu v 92–98 % pokusů | zkreslení do 0,25 nebo jen špatné pokrytí PŘEPRACOVAT, jinak ZASTAVIT |
| P6 | F1: p ≥ 0,05 | p 0,01–0,05 PŘEPRACOVAT, pod 0,01 ZASTAVIT |
| P7 | F2: odhad v absolutní hodnotě nejvýš 0,25 bodu | nad 0,25 a p < 0,05 PŘEPRACOVAT; nad 0,50 a p < 0,05 ZASTAVIT; nad 0,25 a p ≥ 0,05 nerozhodnuto, uvést |
| P8 | Účinek 2 body vložený do skutečných nálezů (přes předchůdce z cizího dne) se při chybě celého období najde aspoň v 80 % pokusů a účinek 0,5 bodu se vykáže, s jakou silou | ZASTAVIT |

POKRAČOVAT jen při splnění všech. Rozhoduje nejhorší výsledek. F1 je při 40 dnech slabý test; jeho chyba se uvede vedle p.

## Soukromí a etika
VIN se hned při načtení nahradí náhodným číslem, převodní tabulka se neukládá a stažený soubor se po zpracování smaže. Čísla stanic a techniků se nahradí náhodnými. Nikde se nevypíše výsledek konkrétní stanice, technika ani auta, ani krajské součty. Zveřejnit lze jen celostátní součty.

## Co neukáže
- Proč se nález změnil: únava, kontrast, spěch a zdržení mají stejný projev.
- Zda bylo rozhodnutí správné. Skutečný stav auta neznáme.
- Riziko předchozího auta zastupuje jeho nález jen v průměru: starší auto může technika ovlivnit i jinak než závadou.
- Přidělování aut není los. Rozdíl proti kolegovi odstraní jen to, co je na stanici společné.
