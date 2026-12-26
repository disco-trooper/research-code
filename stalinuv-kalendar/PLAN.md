# Stalinův kalendář a počasí: konečný plán (verze 3, 24. 12. 2026)

Stav: **hotovo, nenašli jsme nic** (`vysledky/VYSLEDEK.md`). Plán níže se od spuštění nezměnil.

## Otázka
Lišil se u velkých a průmyslových měst SSSR rozdíl denní a noční teploty ve společných dnech volna (6., 12., 18., 24., 30.) od ostatních dnů?

## Data
GHCN-Daily (NOAA), 1. 12. 1931 – 26. 6. 1940, stanice s TMAX i TMIN aspoň v 80 % dnů. Seznam 28 městských a průmyslových a 100 odlehlých stanic je zmrazený (`data/seznam_stanic.csv`, SHA-256 `4c41eab3ec7517736a23b3e7ba0837f4724b547026b2ab61f47bfb71d742d341`).

## Hlavní výpočet: jediný
1. **Hlavní číslo H** = průměr kontrastů 28 městských stanic minus průměr kontrastů 100 odlehlých. Kontrast je průměr rozdílu TMAX − TMIN ve dnech volna minus průměr v ostatních dnech. Kontrast měst M a odlehlých O se uvede vždy, ale závěr určuje H.
2. Použijí se jen dny s TMAX i TMIN bez příznaku QFLAG, nic se nedoplňuje. Klouzavý průměr zahrnuje den ±15 dní včetně dnů volna, svátků a 31. dnů; vyžaduje aspoň 15 platných dnů, na krajích období se okno zkrátí. Vynechané dny se odstraní až po jeho odečtení. Kontrast se počítá pro každou stanici zvlášť, stanice mají stejnou váhu. Odlehlé hodnoty se neořezávají a žádná stanice se nevyřadí.
3. Dnem volna je místo 30. února 1. březen. Vynechat 31. dny a svátky 22. 1., 1.–2. 5., 7.–8. 11. a od roku 1936 také 5. 12.
4. Náhoda: 5 000 kalendářů, posun k = 0–5 nezávisle v každém měsíci, volno ve dnech 6−k až 30−k; při k = 0 v únoru je volno i 1. března. Semínko 19311202. p = (1 + počet |H náhodné| ≥ |H|) / 5 001. Interval je H ± q, kde q je 4 751. nejmenší |H náhodné|.

## Jak se výsledek přečte
| Výsledek | Závěr |
|---|---|
| p(H) ≤ 0,05 | městský rozdíl; před zveřejněním nutný nezávislý přepočet |
| p(H) > 0,05 a p(M) ≤ 0,05 | neurčeno; rozdíl ve městech nelze odlišit od odlehlých stanic, za nález se nevydává |
| jinak | nenašli jsme nic; uvést interval H |

## Zámek
Kód `kod/05_hlavni.py` a SHA-256 všech použitých teplotních souborů jsou v gitu (`vysledky/zamek_hlavni.json`). Program odmítne běžet se změněnými soubory i podruhé. Každá pozdější změna se přizná jako dodatečná.

## Vedlejší výpočty (nemění hlavní závěr)
- Stanice mimo tehdejší SSSR; sedm stanic u těžkého průmyslu; H před rokem 1936 a po něm (jen orientačně); TMAX a TMIN zvlášť; sedmidenní rytmus (neděle proti ostatním dnům).
- Kontrola zápisu: podíl chybějících dnů a hodnot končících ,0 nebo ,5 ve dnech volna a v ostatních; H jen proti ostatním sudým dnům. Uvede se hned vedle hlavního výsledku. Důvod: všechny dny volna jsou sudé a pozorovatelé část jiných měření dělali jen v sudé dny.

## Co neukáže
- Že za rozdílem stojí kouř a prach.
- Asi čtvrtina dělníků podle Wikipedie společné volno neměla a hutě jely nepřetržitě. Venkov žil dál po sedmi dnech. Skutečný vliv tak může být rozředěný.
- Nulový výsledek nerozhodne spor o dnešní víkendový efekt.
- Posun dnů je proti hodinovým hlášením ověřen jen u 19 z 28 městských stanic. Pozorovatel mohl v den volna měřit jinak; odlehlé stanice to odhalí, jen když se to dělo i tam.

## Změny proti verzi 2
Zapracováno všech šest nutných úprav oponenta (`vysledky/OPONENTURA.md`), žádná po zhlédnutí výsledku.

## Změny proti verzi 1
Zapracováno všech osm návrhů ze zkoušky. Nejdůležitější: náhodné kalendáře při zkoušce mohly prozradit část výsledku, proto zkouška skutečné dny mazala; skupina se jmenuje podle toho, čím opravdu je; svátek 5. 12. platí až od roku 1936.
