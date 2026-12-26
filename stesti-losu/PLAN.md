# Štěstí při losu a dráha hráče: plán zkoušky

Zapsáno 26. 12. 2026 před stažením dat. Dosud jsem četl jen nápad, posudek a jejich skripty. Verdikt posudku byl POKRAČOVAT s opravami, jeho oddíl 5 beru jako zadání.

## Otázka
O kolik bodů změní jedna výhra navíc, kterou začátečníkovi přidělil los v některém z jeho prvních deseti turnajů, šanci, že bude v pátém roce hrát hlavní soutěž?

## Data
[Kopie archivu výsledků Jeffa Sackmanna](https://huggingface.co/datasets/Aneeshers/tennis-sackmann-archive), verze `8ac86f7c`, CC BY-NC-SA 4.0: všechny zápasy dvouhry mužů a žen a žebříčky. Kontrolní součty uložím do gitu před prvním výpočtem. Soubory se jmény hráčů nestahuji, sloupce se jmény se nečtou. Ven jdou jen souhrny.

## Výběr
Celek, žádný vzorek. Řádek = hráč v jednom turnaji. Platí všechno:
- první zápas hráče v datech: muži od 1. 1. 1993, ženy od 1. 1. 1996,
- jedna z jeho prvních deseti hlavních soutěží, počítáno ze všech turnajů, i nepoužitelných (při stejném datu rozhoduje kód turnaje),
- hráč nebyl nasazený ani náhradník (LL, Alt, AL, A),
- turnaj začal do 30. 4. 2021, má 16 až 128 hráčů a celý pavouk jde bez rozporu složit z výsledků,
- nasazených je přesně čtvrtina a **v každé čtveřici pavouka je právě jeden**.

## Zásah: štěstí z celého pavouka
**Síla** = Elo (začátek 1500, krok 250/(n+5)^0,4, bez kontumací) a počet zápasů n, jen z turnajů, které začaly dřív. Šance na výhru = logistická funkce 1,48983·d + 0,18156·(l₁−l₂) + 0,07913·d·min(l₁, l₂), kde d je rozdíl Elo/400 a l = ln(1+n). Čísla jsou pevně z návrhu.
**Štěstí** = očekávaný počet výher při skutečném losu minus průměr přes 2 000 nových losů. Nový los nechá nasazené na jejich místech a ostatní náhodně zamíchá. Semínko 20261226 a kód turnaje.

## Hlavní test (jen ostrý běh)
**Výsledek:** aspoň jeden zápas hlavní soutěže 1 462 až 1 826 dní po začátku turnaje. Kdo skončil, má „ne“. Od výsledku se odečte, co předpoví Elo, Elo², ln(1+n), věk, věk², pořadí v žebříčku (ln), chybějící věk a pořadí, pohlaví, pořadí turnaje, očekávaný počet výher a jednotlivé roky. Hlavní číslo je sklon zbytku na štěstí. Interval 95 % = číslo minus kvantily téhož čísla z 2 000 nových losů.

| Interval | Závěr |
|---|---|
| celý nad nulou | **Štěstí zůstává.** |
| celý pod nulou | **Smůla prospívá.** |
| celý v ±2,5 bodu | **Štěstí se z velké části smaže** (mez je asi 40 % běžné souvislosti, 6,6 bodu). |
| nad nulou nebo pod nulou a zároveň v ±2,5 | Stopa je, ale malá. |
| nic z toho | Nevíme. |

Věta vždy uvede interval. Když je nad nulou a zároveň obsahuje 2,5, přidá „jak velké, neznáme“.

**Doplnění, jen popis:** 1. až 4. rok (první s poznámkou „body ještě platí“); první pětistovka a 250 v 5. roce ze žebříčků; hráči bez žebříčku; muži; ženy; jen první kolo; turnaje bez náhradníků; „hraje v 5. roce a jeho Elo po posledním zápase okna je nad mediánem hráčů téhož pohlaví a roku“; běžná souvislost jedné výhry.

**Kontrola:** týž výpočet na výsledku „hrál hlavní soutěž v roce před turnajem“. Když jeho 99% interval neobsahuje nulu, hlavní výsledek neplatí.

## Zkouška: co ověří
Štěstí skutečného losu se ve zkoušce spojí jen s údaji známými **před** turnajem. Síla se počítá výhradně z nových losů. **ZASTAVIT,** když platí cokoli:

| Pravidlo | Mez |
|---|---|
| Průměrné štěstí v celku | \|t\| nad 3 |
| Průměrné štěstí v některém tříletí (1993–95, 96–98, …) | \|t\| nad 4 |
| Věk, chybějící žebříček, pořadí, Elo, zkušenost, turnaje v minulém roce, kvalifikant, volná karta, pořadí turnaje | některý \|t\| nad 3,5 |
| Dva nezávisle napsané programy, štěstí v 1. kole (přesný průměr, ne losováním) | rozdíl nad 0,01 u více než 1 % řádků |
| Tytéž programy, výběr řádků | liší se víc než 1 % |
| Nejmenší poznatelný účinek (2,8 × chyba) | nad 2,5 bodu |
| Umělé světy: skutečná nula / dva body | „smaže se“ pod 80 % / „zůstává“ pod 70 % |
| Program nenajde vložený účinek nebo po přerušení dá jiné číslo | ano |

t počítám dvakrát, z nových losů a z chyb seskupených po hráčích (u průměru prostě z rozptylu). Rozhoduje větší. Druhý program čte původní soubory jinou knihovnou a s prvním nesdílí žádný kód.

Vedle, bez meze: kolik řádků odpadne a proč, pokrytí dat po měsících do dubna 2026, shoda s programem autora návrhu, štěstí z celého pavouka druhým programem na 500 náhodných turnajích.

## Síla
Podle posudku: 119 093 řádků, 27 689 hráčů, 18 305 losů, chyba 0,68 bodu, poznatelných 1,9 bodu při běžných 40,3 %. Skutečná nula se pozná v 87 až 91 %, dva body v 79 až 84 %.

## Kde se od posudku liším
1. **Nasazení zůstanou přesně na místě,** nelosují se ani uvnitř svých částí. Stačí pak jediný předpoklad, že ostatní se losují náhodně, a nezáleží na tom, podle jakého pravidla se nasazovalo.
2. **Elo bere jen turnaje s dřívějším začátkem.** Autorův program započítal i kvalifikaci téhož turnaje a jiné turnaje z téhož týdne.
3. **Jeden nasazený v každé čtveřici** navíc: zachytí špatně označené nasazené, i když počet sedí.

## Nejsilnější jiné vysvětlení
**Účinek nese žebříček, ne hráč.** Šťastná výhra dá body, body dají lepší turnaje. Body z turnaje platí 52 týdnů, v pátém roce už přímo nepůsobí; nepřímé nabalování je právě to, co hledáme. Oddělí se jen přímá část: první rok je označený a výsledek se měří až v pátém. Zda jde o body, peníze nebo hlavu, studie nerozliší.
**Kdo dostal těžký los, mohl se odhlásit** a v datech chybí. Hlídá to průměrné štěstí a výpočet na turnajích bez náhradníků.

## Co z výsledku neplyne
- Nic o náhodě v životě, jen o štěstí na soupeře v prvních deseti turnajích. Jde o malou dávku.
- Že účinek způsobila výhra: los mění i soupeře.
- Nic o sebedůvěře ani o jednotlivých hráčích.
- Potvrzení ani vyvrácení Maityho a kol. (2025), ti zkoumali vstup do turnaje.
- „Nehraje“ neznamená konec: hráč mohl hrát jen kvalifikace, které v datech často chybějí.
- „Smaže se“ neznamená nulu, jen účinek do 2,5 bodu.

## Dodatek z 26. 12. 2026, během zkoušky, před ostrým během
Skutečný los dosud nebyl spojen s ničím, co se stalo po turnaji. **12 012 zápasů je v archivu dvakrát,** skoro všechny z kvalifikací žen, protože je vedou dva soubory. Do Elo a počtu zápasů by vstoupily dvakrát. Oba programy proto berou zápas (turnaj, kolo, vítěz, poražený) jen jednou. Výběr, meze ani závěry se nemění.

## Dodatek 2 podle oponentury, před ostrým během
Tato tabulka nahrazuje závěry z oddílu Hlavní test. Data, výběr, výpočet, interval i mez ±2,5 bodu zůstávají.

| Interval 95 % | Závěr |
|---|---|
| celý nad nulou | **Šťastný los pomáhá.** Když je dolní konec pod 2,5 bodu, věta dodá „účinek může být i malý“. |
| celý pod nulou | **Šťastný los škodí.** Totéž zrcadlově. |
| obsahuje nulu a je celý v ±2,5 bodu | **Velký účinek vylučujeme.** Věta dodá, že nula dokázaná není a že účinek 1 bodu studie nepozná asi ve dvou třetinách případů, 1,5 bodu ve 40 % a 2 body v 16 %. |
| nic z toho | **Nevíme.** |

„Stopa je, ale malá“ odpadá, protože s intervalem ±1,37 bodu nemohla vyjít. „Štěstí se smaže“ se nepíše: studie netestuje, že účinek nejdřív byl a pak zmizel. Věta vždy uvede interval a to, že číslo je přepočet na celou výhru, kdežto obvyklý los dal asi sedminu výhry. Podíl z běžné souvislosti se uvádí jen jako interval. Doplnění nesmí změnit závěr ani jít do titulku.

## Dodatek 3 z 26. 12. 2026, před ostrým během
Dodatek 2 a úpravu programu jsem převzal beze změny z posudku plánu *[Při zveřejnění vynecháno jméno větve a souboru.]*. Ostrý běh se spustí jednou, na losech s otisky `07c6f45f…` (`skutecne.npz`) a `b6c86fb4…` (`nove_celek.npy`), a až po ověření otisků všech zdrojových souborů.
