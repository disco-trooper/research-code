# Pět testů oponenta výsledku, zapsáno před spuštěním (26. 12. 2026)

Známá mi jsou všechna čísla z VYSLEDEK.md a z výpisu. Žádný z testů 2 až 5 jsem předtím nepočítal. Vlastní program (`testy.py`) nepoužívá kód autora, jen jeho seznam služeb. Interval = odhad ± 2,51 × chyba vynecháváním skupin zboží, váhy sad 0,753 a 0,247 jako v zámku.

1. **Přepočet a pravidla.** Spočítám znovu S, interval, obě sady, konec 2019, tříleté hranice, výpočet bez služeb a bez pěti nejsilnějších položek a projdu tabulku závěrů řádek po řádku.
   *Vyvrátí:* rozdíl nad 0,01 v kterémkoli čísle, nebo když platí jiný řádek tabulky.
2. **Zlevňující půlka zvlášť.** S se dá přesně rozdělit na část od položek, které v zemi A zlevňovaly proti průměru, a na část od těch, které zdražovaly. Věta pro laika mluví jen o zlevňování.
   *Vyvrátí větu:* interval zlevňující půlky (obě sady) obsahuje 0. *Vyžádá úpravu:* půlky se liší o víc než 0,5.
3. **Každý přechod spotřebitelských cen zvlášť** (1996–2005 → 2005–2015 a 2005–2015 → 2015–2025).
   *Vyvrátí obecné „náskok trval“:* některý interval obsahuje 0. *Vyžádá úpravu:* přechody se liší o víc než 0,5.
4. **Ceny výrobců po roce 2019: covid, nebo křehkost?** Minulost 2000–2012 je stejná, takže S jde rozdělit na roky 2012–2019 a 2019–2025. K tomu konce 2015 až 2025 a totéž bez pěti nejsilnějších oborů.
   *Covid a energie:* konce 2015–2019 všechny do ±0,20, rozdíl obou částí má interval mimo 0 a část před rokem 2019 zůstane do 0,25 i bez pěti oborů.
   *Křehkost:* neplatí-li kterákoli z těchto tří podmínek.
5. **Nejsilnější jiné vysvětlení: trvalý rozdíl mezi druhy zboží a ceny, které určuje stát.** (a) Od temp odečtu průměr skupiny zboží v zemi, zbude náskok uvnitř skupin. (b) Vynechám tabák, alkohol, vodu, odpady, kanalizaci, dopravu lidí, školy a sociální péči (CP02, CP0441–0443, CP073, CP10, CP124).
   *Vyvrátí „věci mají vlastní náskok“:* interval (a) pro obě sady obsahuje 0. *Vyžádá úpravu:* (b) posune spotřebitelské S o víc než 0,25.

Víc testů nepřidám.
