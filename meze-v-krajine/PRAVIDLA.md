# Pravidla značení a vyhodnocení (zapsáno před značením, 24. 12. 2026)

## Výběr čtverců
- Rámec: síť 500 × 500 m přes celé Česko. Seřazeno podle kraje a výšky, rozděleno na 30 stejně velkých vrstev, v každé vylosované pořadí 12 náhradníků (`vysledky/losovani.csv`, semínko 20261225).
- V každé vrstvě se bere první čtverec, jehož starý snímek existuje a je na něm aspoň polovina zemědělské půdy (pole, louky, sady). Posuzuje se na zmenšenině 2 m/pixel, kde úzké meze nejsou vidět. Každé odmítnutí se zapíše do `vysledky/vyber.csv`.

## Co se značí na starém snímku
| Kód | Význam |
|---|---|
| M | Mez: pás s vlastní šířkou mezi dvěma zemědělskými plochami, tónem nebo povrchem odlišný od obou stran; travnatý, i s ojedinělým keřem |
| D | Dřevinný pás: koruny stromů nebo keřů nejméně na polovině délky |
| C | Cesta: souvislý pás vedoucí odněkud někam, s kolejemi nebo světlým povrchem; krajnice se zvlášť neznačí |
| S | Pouhý styk polí: jen změna tónu nebo tenká brázda bez vlastní šířky |

- Nejkratší značka 20 m. Okraj lesa, zahrady, zástavba, vodní tok a železnice se neznačí.
- Váhám mezi M a S: M jen tehdy, když jsou vidět oba okraje pásu.
- Značí se lomená čára osou prvku.

## Zobrazení a dva průchody
- Měřítko 4 pixely obrazovky na metr. Čtverce po čtvrtinách 250 × 250 m, zkušební okna 125 × 125 m po čtyřech na listu. Roztažení tónů mezi 1. a 99. percentilem, stejné pro vše.
- Každý průchod má vlastní náhodné pořadí, otočení a zrcadlení i vlastní bezvýznamná čísla obrazů. Značky prvního průchodu se během druhého neotvírají.
- Klíč (`data/klic.json`) se nevypisuje a otevře ho až `04_vyhodnoceni.py` po uložení obou průchodů. Do té doby se neopravují žádné značky.

## Zkušební okna (celkem 270)
- 100 umělých mezí: 25 širokých 1 m, 50 širokých 2 m, 25 širokých 3 m, vložených do skutečných starých snímků.
- 100 umělých styků polí: stejná okna, stejné rozdělení rozdílu tónů; polovina má navíc brázdu 0,3–0,6 m.
- Umělé prvky leží jen tam, kde průměrný profil podél čáry nemá v původním snímku vlastní linii.
- Kontrast umělých mezí vůči okolí se losuje z kontrastů naměřených automaticky na skutečných dochovaných mezích, které nejsou ve zkoušce.
- 70 dochovaných mezí: LPIS, druh „Mez“, délka aspoň 60 m, střední šířka nejvýš 10 m a terénní stupeň v DMR 5G aspoň 0,5 m. Stupeň zastupuje důkaz stáří; že mez stála už před rokem 1953, je předpoklad. Starý snímek se při výběru neprohlíží.

## Vyhodnocení
- Zásah: aspoň polovina délky cíle leží do 6 m od značky M nebo D, jejíž směr se liší nejvýš o 25°. Stejné pravidlo platí pro umělé meze, dochované meze i styky.
- Podíly se počítají jako průměr obou průchodů; k nim každý průchod zvlášť a 95% interval (Wilson).
- Rozdíl délek: |A − B| / průměr(A, B) ze součtu délek M přes všechny čtverce; vedle toho M + D. Délky samotné ani hustota na km² se nevypisují.
- Podmínky „stop“ z plánu se posuzují podle bodového odhadu.
- Oprava chyb: podíly z jedné náhodné poloviny umělých oken, použité na druhou polovinu se známou délkou; opakovaně pro různé poměry mezí a styků.

## Upřesnění před začátkem značení
- Umělé meze a umělé styky leží v různých oknech stejného druhu, aby dvojice téhož místa neprozradila rozdíl.
- Otisk klíče před značením je v `vysledky/klic.sha256`; stejným způsobem jsou zapsané i oba seznamy listů.
- Číslo listu je společné pro obrázek a zápis v `vysledky/znacky_A.txt` a `znacky_B.txt` (třída a body v pixelech listu).
