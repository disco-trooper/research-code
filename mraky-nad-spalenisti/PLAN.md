# Mraky nad spáleništi: plán zkoušky (návrh, 24. 12. 2026)

**Stav: ukončeno 24. 12. 2026.** Zkouška neprošla, viz `vysledky/ZKOUSKA.md`.

## Otázka
Je nad velkým spáleništěm v kanadských lesích v následujících čtyřech letech v létě odpoledne víc, nebo méně mraků než nad okolním lesem?

- Ano: výpočtům vlivu požárů na klima chybí jedna položka.
- Ne: rozdíl proti okolí je menší než přesnost měření. Neznamená to, že požár oblačnost nemění v širším okolí.

## Data
- Kanadské obvody požárů NBAC: https://cwfis.cfs.nrcan.gc.ca/downloads/nbac/ (2008–2017, aspoň 300 km²; 147 před vyřazením).
- Aqua MODIS, denní průchody kolem 13:30, do roku 2021.
- Možný nezávislý soudce: lidar CALIPSO, který mraky měří laserem, a nezávisí tedy na teplotě povrchu jako MODIS. Stažení podle nalezených zdrojů vyžaduje bezplatný účet NASA Earthdata; založit ho by musel majitel.

## Hlavní problém
Spálená zem je teplejší a jinak barevná. Družice proto může mraky hůř poznat a my bychom naměřili chybu přístroje.

Oponent chce ověřit chybu na ±0,2 procentního bodu ručním hodnocením snímků. Podle mého výpočtu to ručně nejde: při 5 % chybných označení by bylo potřeba asi 180 000 nezávislých bodů v každé ze čtyř skupin (spáleniště/okolí × před/po). S 500 body na skupinu je přesnost jen asi ±3,8 bodu. Ruční kontrola tedy odhalí jen hrubou chybu a skutečné ověření musí přijít odjinud.

## Zkouška
Změna oblačnosti po požárech se při ní nepočítá.
1. Vyřadit nevhodné požáry (hory, voda, další požár v okolí) a spojit blízké požáry téhož roku do shluků.
2. Spočítat, kolikrát CALIPSO v létě přelétl spáleniště a okolí před požárem a po něm a jak přesně by šlo ověřit MODIS. Dráhy se dají posoudit před zakládáním účtu.
3. Ruční kontrola: 500 bodů v každé skupině, dvě nezávislá hodnocení, bez informace o skupině. Slouží jen k odhalení hrubé chyby.
4. Změřit přirozený šum na místech, která hořela až později, s okolím 30–60 a 60–100 km.

## Kdy skončit
| Podmínka | Důsledek |
|---|---|
| Méně než 60 požárů nebo 30 nezávislých shluků | stop |
| Dvě hodnocení se shodnou v méně než 90 % bodů | stop |
| Ruční kontrola ukáže chybu družice, jejíž 95% interval neobsahuje nulu | stop pro MODIS |
| Není nezávislé měření, které chybu omezí aspoň na ±1 bod | stop |
| Šum dovolí poznat až změnu nad 1 bod | stop |

Hlavní závěr smí tvrdit jen změnu větší, než je ověřená chyba družice.

## Hlavní výpočet (až po zkoušce)
Spáleniště minus okolí, roky +1 až +4 minus −5 až −1, bez roku požáru; chyba po shlucích a letech. Kontroly: neshořelá místa se stejným suchem, trend před požárem, noc. Sibiř jen jako doplněk, protože podobná data už použil Xu 2022.
