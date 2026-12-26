# Jak se text předpovědi převede na čísla (verze 2, 25. 12. 2026)

Zapsáno před otevřením nových dvaceti listů. Verze 1 je v commitu 930b5e5. Změny vycházejí jen z dvaceti starých listů a jsou označené **[v2]**. Přepisovač opisuje text doslova, převod dělá až program. Když pravidlo chybí, položka je „nepoužitelná“; nové pravidlo se nepřidává.

## Směr
1. Stupnice 0–360°, S = 0, V = 90. „-ly“, „-erly“, „-ward“ nic nemění (southerly = S). „SW by W“ je o 11,25° dál od SW k W.
2. **„A to B“, „A–B“, „between A and B“:** kratší oblouk od A do B. Přesně protilehlé směry: po směru hodinových ručiček od A k B. Citlivost: druhá strana.
3. **„A to B and C“, „A, B, C“:** cesta v napsaném pořadí, každý krok podle bodu 2; výsledkem je celý projitý oblouk. „A by B to C“, kde B není sousední dílek, je cesta přes B.
4. **„A or B“:** nejkratší oblouk, který obsahuje obojí.
5. **„SW to NW & back“:** zpáteční cesta oblouk nemění, tedy SW až NW. Pořadí v čase se neboduje.
6. **„in places to SW“, „at times“, „perhaps“:** směr se přidá k oblouku. Soupeř dostane stejně širokou výseč, neurčitost tedy nic nevynáší. Citlivost: bez přídavku.
7. **„as next above“, „as above“, „do.“, uvozovky:** převezme se celý text kraje bezprostředně výš, i s jeho odkazem. **[v2]** Stejně platí „Similar“, „Similar to next above“ a samotné „next above“. Stojí-li vedle vlastní směr nebo síla, platí vlastní. Odkaz „as yesterday“ je nepoužitelný.
8. **„veering“:** po směru hodinových ručiček; **„backing“:** proti nim. Mají přednost před kratším obloukem.
9. **„variable“** samo: nepoužitelné. S uvedeným směrem platí uvedený směr.
10. Každý oblouk se na obou koncích rozšíří o 22,5°. Samotné „SW“ má tedy výseč 45°. Po rozšíření přes 270°: nepoužitelné.
11. Text společný pro dva dny platí pro oba. Rozdělení „první den / druhý den“ má přednost.
12. Nečitelné slovo ve směru: položka nepoužitelná. Přepisovač píše `[?]`, nehádá. **[v2]** Vadí jen `[?]` před prvním směrem, přilepené ke směru, po spojce, nebo mezi dvěma směry. Nečitelné slovo až za celým směrem nevadí.
13. **[v2] Hřbet svazku.** Zakryté písmeno směru je `[?]`, položka je nepoužitelná. Částečně viditelné písmeno, které jde poznat, se počítá jako viditelné. Tahy na okraji patří protější straně. Zakrytý začátek jiného slova („…laces“) se doplní.
14. **[v2] Červené opravy.** Platí opravené znění. Červeným inkoustem je list dole i podepsán zkratkou (na listech z roku 1865 „T. H. B.“), opravoval tedy ten, kdo předpověď schvaloval. Že oprava předcházela vydání, je úsudek; v ostrém běhu se ověří na dvaceti dnech proti novinám.
15. **[v2] Období předpovědi.** Sloupec s nadpisem „since last report“, „between this and last report“ nebo „previous to this report“ popisuje minulost a nikdy se nebere jako předpověď. Nadpis „till next report“, „till to-morrow night“ nebo „before Sunday night“ zahrnuje příští ráno, je to tedy předpověď na zítřek. Je-li jen jeden takový sloupec, druhý den chybí.

## Skutečnost
**[v2]** „Z“ (může vypadat jako Y) je bezvětří. Směr zapsaný číslem jsou dílky po 11,25°: NNE = 2, E = 8, N = 32. Ručně vepsaná stanice u škrtnutého tištěného jména ho nahrazuje.

Směr se bere z listu následujícího dne. Bezvětří (síla 0 nebo „calm“) a chybějící směr se do podílu nepočítají; kraj musí mít aspoň dvě stanice se směrem. Směr na hranici výseče je uvnitř.

- **8 hodin ráno:** list ze dne D předpovídá D + 1, skutečnost je ranní měření na listu D + 1.
- **Největší síla od minulé zprávy:** předpověď na D + 1 se srovnává s listem **D + 2**, protože jeho sloupec pokrývá dobu od rána D + 1. Když list D + 2 nevyšel, dvojice odpadá.

## Síla (vedlejší)
Stupně podle stupnice vytištěné na listu. Když tam není: calm 0–1, light 1–3, moderate 3–5, fresh 5–6, strong 6–8, gale 8–10, storm 10–12. „A to B“ je rozsah od spodku A po vršek B, „in places“ jako u směru. Soupeř má stejně široký rozsah.

## Stanice a kraje
Napíše-li list hranice krajů, platí ty. Jinak:

| Kraj | Stanice |
|---|---|
| Sever / Skotsko | Thurso, Wick, Nairn, Aberdeen, Leith, Ardrossan, Greenock, Berwick |
| Irsko | Portrush, Greencastle, Galway, Valentia, Queenstown, Cape Clear, Roche's Point |
| Střed a západ | Liverpool, Holyhead, Pembroke, Bristol |
| Východ | Shields, Scarborough, Hull, Yarmouth |
| Jihozápad | Penzance, Plymouth, Weymouth, Portland |
| Jihovýchod | Portsmouth, Dover, London |

„Jih“ je jihozápad a jihovýchod dohromady, „Západ“ Irsko a střed. Rozdělení severu, Irska, východu a jihu odpovídá příkladu ve zprávě z roku 1866. Pevnina (Helder, Brest, Lisabon a další) se nepočítá. Neuvedená britská stanice jde do kraje nejbližší uvedené stanice.

**Doplněno 25. 12. 2026 po stažení, před přepisem.** Listy ze září až listopadu 1863 mají jiné kraje a tisknou jejich hranice. Podle věty „napíše-li list hranice krajů, platí ty“: *North East* je Caithness až Lincoln, *West* Donegal až Cornwall (s Penzance), *South* pobřeží Kanálu, *South East* Dover až Lincolnshire (Dover, Londýn, Yarmouth). Některé opravy jsou modré, ne červené; platí pro ně obecné pravidlo, že škrtnuté se vynechá a vepsané platí.

**Doplněno 25. 12. 2026, plán 3.** Kew patří k Jihovýchodu, Milford ke Středu, Jersey k pevnině; „Scarboro“, „Queenston“ a „Valencia“ jsou Scarborough, Queenstown a Valentia. Neznámé čitelné jméno stanice nebo kraje zastaví program. Nadpis levého sloupce musí jmenovat den po datu listu; u „before“ a „till“ stačí, že ho zahrnuje (bod 15). Pole, které odkazem přebírá barevně opravený směr, se počítá také jako opravené.
