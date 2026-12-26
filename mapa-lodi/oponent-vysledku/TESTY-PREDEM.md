# Oponentura výsledku: čtyři testy zapsané předem (25. 12. 2026)

Zapsáno a commitnuto před spuštěním. Jiné testy nepřidám. Data autora jen čtu.

**Co už vím, není to tedy naslepo.** Četl jsem výsledek, CSV, výpis, oponentury i oba přepočty. Pro test 3 jsem si z CSV už z hlavy odhadl součet za 25 zemí (nejméně asi 737, náhodně asi 878, skutečnost 805 tisíc km²); nové je jen rozdělení po zemích a jiné prahy. Tvar pořadových čísel jsem si prohlédl **mimo Evropu** (8 řádků mapy u Severní Ameriky). V evropských zemích jsem ho neviděl.

## Test 1: Je vyřazená plocha důsledkem vady i při jiné četnosti hlášení?
Autor předpokládá jedno hlášení za hodinu. Pro každý čtverec s vyřazenou plochou A vezmu **nejvyšší** ze čtyř ročních hodnot EMODnetu, celou ji přisoudím jedinému čtverečku lodní mapy (výhodné pro mapu) a násobím 74 měsíci a četností 1, 10, 60, 360 a 1 800 hlášení za hodinu (1 800 = jedno za 2 s, nejrychlejší vysílání AIS). Spočítám, kolik A by i se správnými počty prošlo přes 21 024 000, celkem a po zemích.
- **Vyvrátí** větu „celá vyřazená plocha je nejspíš důsledkem vady“: při 60 hlášeních za hodinu projde víc než 5 % A.
- **Podmíní** ji (musí se připsat četnost): víc než 5 % projde až při 360 nebo 1 800.
- Jinak věta platí bez ohledu na četnost.

## Test 2: Jsou v každé zemi čísla nad prahem pořadí buněk?
Beru buňky lodní mapy nad prahem se středem ve čtverci, kde má země A > 0. Buňka je „v pořadí“, když mezi deseti nejbližšími nadprahovými buňkami na každé straně **téhož řádku** je aspoň jedna, jejíž hodnota se liší nejvýš o vzdálenost v buňkách + 10. Skutečné počty kolem 30 milionů by se jen náhodou lišily o tisíce. Kontrola: totéž proti řádku posunutému o 20 až 200 řádků.
- Země **prokázána**: v pořadí aspoň 90 % buněk a kontrola pod 5 %. **Zčásti**: 50 až 90 %. **Neprokázána**: pod 50 % nebo kontrola aspoň 5 %.
- **Vyvrátí** „ve všech zemích jsou to pořadí“: aspoň jedna země s A > 0 je neprokázaná. Bosna má A = 0 a důkaz tam být nemůže.

## Test 3: Co z 805 181 km² klidného moře říká něco o mapě?
Při stejné vyřazené ploše spočítám v každé zemi klidné vyřazené moře (a) nejmenší možné, tedy při ideálním výběru nejrušnějších míst, (b) při náhodném výběru, (c) skutečné. Prahy 0,25, 1, 3 a 10.
- Titulek je **zavádějící**, když by aspoň 75 % čísla vzniklo i při ideálním výběru stejné plochy. Pak o kvalitě mapy nevypovídá a hlavní větou má být podíl ztraceného klidného moře (F), rušného moře (H) nebo srovnání s náhodou.
- Titulek **obstojí**, když je to pod 50 %. Mezi tím stačí doplnit srovnání.

## Test 4: Sedí text s CSV, CSV s mezivýsledky a závěry s pravidly?
Vlastním programem: (a) čísla tabulky a textu ve `VYSLEDEK-EVROPA.md` proti `evropa.csv` se zaokrouhlením, (b) L, H, F, H − F, přínos a klidná plocha znovu z uložených čtverců a EMODnetu, (c) verdikty zemí i celku znovu z pravidel (tabulka změny 8, 75 %, 500 km²).
- **Vyvrátí** shodu: jakýkoli rozdíl nad zaokrouhlení (a), nad 0,01 p. b. (b), nebo jeden jiný verdikt (c).
