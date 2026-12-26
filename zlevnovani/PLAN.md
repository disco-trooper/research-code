# Vydrží náskok ve zlevňování? Plán

Zapsáno 26. 12. 2026 dřív, než jsem otevřel data. Znám jen čísla z návrhu a posudku. Přijímám otázku, míru S a oddíl 5 posudku; čtyři zpřesnění jsou níže.

## Otázka
**Kolik z náskoku, o který věc za zhruba deset let zlevnila proti ostatním, vydrží v dalším období?**

S = kov(minulé tempo v zemi A, příští v zemi B) / kov(minulé v A, minulé v B), přes všechny dvojice různých zemí. 1 = vydrží celý, 0 = zmizí. Tempo je změna logaritmu ceny za rok minus průměr země. Každá položka má stejnou váhu, přechody mezi obdobími se sečtou.

## Data
| Sada | Úplné řady | Vyřazeno předem |
|---|---|---|
| **1. Spotřebitelské ceny**, Eurostat `prc_hicp_aind`, čtyřmístné položky | každý rok 1996–2025; hranice 1996, 2005, 2015, 2025 | součty EU a eurozóny, Turecko, zdraví CP06, energie CP045 a CP0722, elektronika CP08 a CP091 |
| **2. Ceny výrobců**, Eurostat `sts_inppd_a`, čtyřmístné obory, DE, FR, IT, SE | každý rok 2000–2025; hranice 2000, 2012, 2025 | C19, C20, C24, elektronika C26, zdraví C21 a C3250 |
| Kontrola bez verdiktu | Bank of Japan (299 + 114 položek), Statistics Canada 18-10-0266 | – |

Položka musí být úplná aspoň ve dvou zemích. Počítá se celek; losem se vybírají jen řady ke kontrole čtení, semínko 20261226.

## Hlavní výsledek
Vážený průměr S obou sad. Váhy jsou převrácené rozptyly z umělých světů s S = 0,5 a zamknou se ve zkoušce. Interval vznikne vynecháváním skupin zboží. Násobek chyby se ve zkoušce nastaví tak, aby interval pokryl pravdu aspoň v 95 % v nejhorším z umělých světů, nejméně však 2,0.

**Zpřesnění proti posudku**
1. **Skupiny jsou společné oběma sadám.** Potraviny u spotřebitele a u výrobce nejsou dva nezávislé důkazy: CP01+C10, CP02+C11+C12, CP03+C13+C14+C15, CP05+C27+C31, CP07+C29+C30, CP09+C18+C32. Ostatní oddíly jsou samostatné.
2. **Váhy nezávisí na výsledku.** Chyba odhadnutá z výsledku sama klesá, když je S blízko 1.
3. **Laťka stálého tempa Z.** Měření dvou zemí odstraní chyby každé země, ale ne roční výkyvy společné všem. I při dokonale stálém tempu proto vyjde S menší než 1. Z odhadnu ze společných ročních výkyvů uvnitř období (rozptyl a závislost sousedních let), bez spojení období. Tábor stálého tempa padne, jen když je celý interval pod Z, ne pod 1.
4. **Zdravotnické výrobky** ven i z druhé sady, stejně jako CP06.

## Závěry předem (platí první splněný řádek)
| Výsledek | Věta |
|---|---|
| Sady se liší o víc než 0,5, nebo tříleté hranice či konec 2019 posunou S o víc než 0,25 | **Bez hlavního závěru:** výsledek závisí na volbě dat nebo let |
| Interval celý nad 0,5 | **Většina náskoku vydržela**, prodlužovat minulé tempo se vyplácelo víc než čekat zastavení. Titulek ANO |
| Interval celý pod 0,5 | **Většina náskoku zmizela**, prodlužovat minulé tempo škodilo. Titulek NE |
| Obsahuje 0,5, je nad 0 a pod Z | **Mýlí se oba tábory**, výsledkem je srážka 1 − S |
| Nad 0, ale ne pod Z | Padlo jen úplné střídání vítězů |
| Pod Z, ale ne nad 0 | Padlo jen stálé tempo |
| Jinak | **Nevíme** |

K prvním dvěma větám program připíše, zda padlo i Z a 0. Když je celý interval nad 1, napíše „náskok se zrychlil“, pod 0 „pořadí se obrátilo“.

**Povinný dovětek první věty:** když se spotřebitelské S liší o víc než 0,25 po vynechání služeb („drží to hlavně rozdíl zboží a služeb“) nebo když se hlavní S liší o víc než 0,25 po vynechání pěti nejsilnějších položek každé sady („drží to pár položek“).

## Vždy vedle výsledku
Každá sada zvlášť · S s elektronikou · podíl pěti nejsilnějších položek · desetina nejrychleji zlevňujících věcí v jedné zemi a co dělaly dál v ostatních · chyba předpovědi, když náskok trvá, zastaví se, trvá napůl (předpověď z ostatních zemí).

**Kontroly:** tříleté hranice (vnitřní hranice b: konec minulého = průměr b−3 až b−1, začátek příštího = b+1 až b+3; krajní = první a poslední tři roky) · konec 2019 · pořadí místo tempa · bez zemí, kde průměrná položka v některém období zdražovala o víc než 5 % ročně · jen zboží · Japonsko (hranice 1985, 1995, 2005, 2015, 2025) a Kanada (tytéž) obyčejným sklonem, bez výroku o táborech.

## Nejsilnější jiné vysvětlení
**Společné otřesy a společné postupy statistiků:** čínský dovoz, drahá energie, stejné úpravy o jakost. S je nevyruší. Energii a covid ukáže konec 2019 a tříleté hranice, zbytek oddělit nejde. Proto závěr smí znít „náskok trval“, ne „technika má vlastní zákon“. Druhé v pořadí je známé zdražování služeb proti zboží; hlídá ho výpočet bez služeb.

## Síla a umělé světy
Podle posudku je chyba S asi 0,12 a jeden tábor padne vždy. Přepočítám to přísněji: S je 0; 0,25; 0,5; 0,75; 1 ve dvou druzích světů. První používá skutečná tempa a skutečné roční průběhy, ale **náhodně přidělené jiným položkám, zvlášť v každém období**, takže nese těžké konce i závislost let. Druhý je hladký a obě sady v něm mají stejné otřesy skupin. I při S = 1 se část tempa změní náhodně. Ve světech běží celé rozhodování včetně pravidla „bez závěru“.

## Zkouška
Minulé a příští období stejné položky se nikde nespojí a žádná tabulka položek s oběma tempy se nevypíše. **POKRAČOVAT**, jen když platí vše; jinak **ZASTAVIT**:
1. **Čitelnost:** dva nezávislé programy (TSV v Pythonu, JSON v jiném jazyce) přečtou 60 losovaných řad shodně aspoň v 99,5 % hodnot.
2. **Chybovost:** tempo za období z ročních a z měsíčních tabulek se liší nejvýš o 0,1 bodu ročně aspoň v 95 % případů z týchž 60 řad.
3. **Druhý zdroj:** ceny výrobců ze švédského statistického úřadu se od Eurostatu liší nejvýš o 0,3 bodu ročně aspoň v 80 % z nejméně 12 řad. Když je nemá, vezmu jiný národní úřad.
4. **Úplnost:** sada 1 má po vyřazení aspoň 20 zemí a 45 položek, sada 2 čtyři země a 90 oborů; zlom nebo jinou definici má v letech hranic nejvýš 5 % řad.
5. **Síla:** při S = 0 je celý interval pod 0,5 a při S = 1 celý nad 0,5 aspoň v 80 % světů; při S = 0,5 padne 0 aspoň v 80 %.
6. **„Nevíme“ a „bez závěru“** dohromady nejvýš v 20 % světů pro každé S.
7. **Planý výrok:** špatná strana od 0,5 nejvýš v 5 % světů pro každé S.
8. **Program:** na umělých datech se známou odpovědí odchylka průměru nejvýš 0,03, shoda s druhým nezávislým výpočtem, po násilném přerušení stejný výsledek.
9. **Novost:** stejný test na více zemích nevyšel.

## Co z výsledku neplyne
Nic o příčině, o Wrightově zákonu (tempo na zdvojnásobení výroby), o bateriích, solárech a jiných nových technikách, které v datech chybějí. Nic o jednotlivé položce, firmě nebo zemi mimo Evropu. „Náskok“ je vždy proti ostatním cenám, ne zlevnění v korunách.

## Dodatek po zkoušce, před ostrým během (26. 12. 2026)
Otázka, data, hranice, vyřazené skupiny, míra S ani tabulka závěrů se nemění. S jsem nepočítal.
1. **Zamčená čísla** (`vysledky/zamek.json`): váhy 0,753 a 0,247, násobek chyby 2,51, laťka Z = 0,674. Program je jen čte a ověří otisky dat.
2. **Laťka Z nesmí být záporná.** U cen výrobců vyšla −0,29: roční výkyvy stačí vysvětlit celý rozptyl temp. Beru 0, nejnižší hodnotu, kterou může stálé tempo dát. Dohromady to laťku zvedá z 0,603 na 0,674.
3. **Kontrola navíc: bez Polska.** Polské řady mají v letech 1996–1998 značku „jiná definice“. Jen se ukáže, závěr nemění.
4. **Povinný dovětek** zní neutrálně („výsledek silně závisí na službách“, „drží pár položek“) a vždy uvede obě čísla.

## Dodatek po oponentuře, před ostrým během (26. 12. 2026)
Mění se jen slova závěru. Míra S, meze ani pořadí řádků tabulky se nemění.
1. **Mez 5 % řad platí dohromady** (rozhodl oponent). Vždy se uvedou obě čísla, 4,1 % a 5,07 %, a to, že tabulka cen výrobců tyto značky vůbec nepoužívá.
2. **Věty o prodlužování** platí pro společné tempo zprůměrované přes země. Když v některé sadě vyjde chyba předpovědi opačně, program to připíše.
3. **Laťka Z** se vysvětlí u každého závěru. U věty „většina zmizela“ program napíše, že padlo i stálé tempo, jak slibuje tabulka.
4. **„Bez závěru“ kvůli rozdílu sad** není důkaz proti žádnému táboru. Umělé světy ve zkoušce měly v obou sadách stejné S. Při dokonale stálém tempu a různých výkyvech sad vyjde „bez závěru“ v 55 až 99 % světů.
