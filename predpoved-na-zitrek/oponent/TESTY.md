# Pět testů oponenta výsledku (zapsáno před spuštěním, 26. 12. 2026)

**Co jsem viděl předem:** celý text výsledku, výpis i plány. Žádný z testů jsem nespustil. Testy 3 až 5 jsou dodatečné, předem daný závěr nahradit nemohou, jen oslabit jeho výklad. Program autora se nemění, čtení beru z `cteni-ostre.csv.gz`.

| # | Test | Co by zjištění vyvrátilo |
|---|---|---|
| T1 | **Přepočet.** Hlavní číslo a kontrola vlastním programem (vlastní probit, plné odhady po vynechání roku) z uloženého čtení, závěr podle tabulky v dodatku PLAN-2 a všechna čísla z textu. Navíc prostý podíl správných „ano/ne“ v obou obdobích, aby bylo vidět, co si pod číslem představí laik. | Hlavní číslo nebo kontrola se liší o víc než 0,3 bodu, vyjde jiný závěr, nebo číslo v textu nesedí nad zaokrouhlení. |
| T2 | **60 polí očima.** Z polí, kde program nesouhlasí a druhé a třetí čtení ano, vylosuji 30 z každého období (semínko 20261227, `random.sample` ze seřazeného seznamu). Stupeň zapíšu z výřezu, než uvidím čtení. Pak hlavní číslo a kontrola bez všech těchto polí. | Víc než 3 chyby ze 60 v „ano/ne“, nebo se bez těchto polí hlavní číslo pohne o víc než 1 bod. |
| T3 | **Smíme říct „nejvýš o 3 body“?** Umělé předpovědi se skutečnými podíly slov a úspěšností kolem 10 bodů, 200 pokusů na řádek: běžný šum, zčásti náhodné „probably“, těžké konce, šikmý šum. Skutečná změna 0 a 4 body. Sleduji, jak často horní 95% mez hlavního čísla leží pod skutečnou změnou a jak často vyjde trojice podobná naměřené (rozdíl „ano/ne“ minus „bez výhrady“ aspoň 3 body). | Větu „nejvýš o 3 body“ vyvrátí, když aspoň v jednom případě slučitelném s naměřenou trojicí mez podstřelí skutečnost ve víc než 10 % pokusů. Předpoklad měřítka zpochybní, když běžný šum dá takovou trojici v méně než 5 %. |
| T4 | **Slova, klima a stálost.** Podíly stupňů a slova „probably“ po obdobích; četnost deště, jeho setrvačnost a síla jednoduchého pravidla. Hlavní číslo s prahem deště 1 mm a 2,5 mm a s polovinami období. | Hlavní číslo se s jiným prahem pohne o víc než 1,5 bodu nebo změní znaménko mimo chybu. Změna uvnitř některého období je větší než změna mezi obdobími a mimo svou chybu. |
| T5 | **Nejsilnější jiné vysvětlení: předpověď častěji jmenuje část státu.** Podíl polí s jmenovanou částí podle citací druhého čtení. Hlavní číslo a kontrola (a) bez těchto polí, (b) když se na část nehledí a platí nejvyšší stupeň pro kterýkoli kus státu. | Vysvětlení padá, když se obě čísla pohnou nejvýš o 0,5 bodu. Potvrdí se, když zmizí aspoň polovina změny v kontrole. |

Jiné testy nepřidám. Rešerše novosti a výběr časopisu testem nejsou.
