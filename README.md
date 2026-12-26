# Kód ke studiím na vyzkum.kobliha.dev

Programy, předem zapsané plány a malé výsledky ke studiím, které vyšly na [vyzkum.kobliha.dev](https://vyzkum.kobliha.dev/). Složka se jmenuje stejně jako adresa studie.

*Code, pre-written analysis plans and small result files for the studies published in Czech at vyzkum.kobliha.dev.*

## Studie

| Složka | Otázka | Stav | Co tu je |
|---|---|---|---|
| [mapa-lodi](mapa-lodi/) | [Kolik moře vezme větrníkům vadná mapa lodí?](https://vyzkum.kobliha.dev/studie/mapa-lodi/) | dopočítáno | plán, kód, výsledky |
| [stalinuv-kalendar](stalinuv-kalendar/) | [Řídilo se počasí Stalinovým šestidenním týdnem?](https://vyzkum.kobliha.dev/studie/stalinuv-kalendar/) | dopočítáno | plán, kód, výsledky |
| [losovani-voleb](losovani-voleb/) | [Vytáhne si starosta jedničku, když losuje jeho vlastní úřad?](https://vyzkum.kobliha.dev/studie/losovani-voleb/) | dopočítáno | plán, kód, výsledky |
| [mapa-sucha](mapa-sucha/) | [Záleží u mapy sucha na tom, kdo ji zrovna kreslí?](https://vyzkum.kobliha.dev/studie/mapa-sucha/) | zastaveno | plán, kód, výsledky |
| [dotaznik-pisa](dotaznik-pisa/) | [Měří dotazník PISA zčásti jen náladu po právě dopsaném testu?](https://vyzkum.kobliha.dev/studie/dotaznik-pisa/) | zastaveno | plán, kód, výsledky |
| [mraky-nad-spalenisti](mraky-nad-spalenisti/) | [Změní velký lesní požár na roky oblačnost nad spálenou zemí?](https://vyzkum.kobliha.dev/studie/mraky-nad-spalenisti/) | zastaveno | plán, kód, výsledky |
| [poradi-na-stk](poradi-na-stk/) | [Záleží na technické kontrole na autě, které šlo na řadu před vámi?](https://vyzkum.kobliha.dev/studie/poradi-na-stk/) | zastaveno | plán, kód, výsledky |
| [konec-skladky](konec-skladky/) | [Zavře se skládka v roce, který provozovatel ohlásil?](https://vyzkum.kobliha.dev/studie/konec-skladky/) | zastaveno | plán, kód, výsledky |
| [narozeniny-o-dvanact-dni](narozeniny-o-dvanact-dni/) | [Kolik lidí má v katalogu narozeniny posunuté o dvanáct dní?](https://vyzkum.kobliha.dev/studie/narozeniny-o-dvanact-dni/) | zastaveno | plán, kód, výsledky |
| [vlaky-pod-hranici](vlaky-pod-hranici/) | [Dojíždějí belgické vlaky podezřele často těsně před limitem zpoždění?](https://vyzkum.kobliha.dev/studie/vlaky-pod-hranici/) | zastaveno | jen plán, kód nevznikl |
| [prvni-predpovedi-pocasi](prvni-predpovedi-pocasi/) | [Uměl první předpovídač počasí víc než říct „zítra jako dnes“?](https://vyzkum.kobliha.dev/studie/prvni-predpovedi-pocasi/) | zastaveno | plán, kód, výsledky |
| [meze-v-krajine](meze-v-krajine/) | [Kolik kilometrů mezí zmizelo z české krajiny?](https://vyzkum.kobliha.dev/studie/meze-v-krajine/) | zastaveno | plán, kód, výsledky |
| [poplatky-bez-vyhlasky](poplatky-bez-vyhlasky/) | [Vybírají obce poplatky, ke kterým jim zanikla vyhláška?](https://vyzkum.kobliha.dev/studie/poplatky-bez-vyhlasky/) | zastaveno | plán, kód |
| [stesti-losu](stesti-losu/) | [Je šťastný los na dráze tenisty znát i za pět let?](https://vyzkum.kobliha.dev/studie/stesti-losu/) | dopočítáno | plán, kód |
| [zlevnovani](zlevnovani/) | [Zlevňuje dál to, co zlevňovalo doteď?](https://vyzkum.kobliha.dev/studie/zlevnovani/) | dopočítáno | plán, kód, výsledky |
| [predpoved-na-zitrek](predpoved-na-zitrek/) | [Zlepšila se předpověď deště dřív, než přišly počítače?](https://vyzkum.kobliha.dev/studie/predpoved-na-zitrek/) | dopočítáno | plán, kód, výsledky |

Každá složka má README s výsledkem, zdroji dat, návodem a seznamem toho, co chybí. Zastavené studie jsou tu také: jejich hlavní výsledek nikdo nespočítal.

## Kdo to dělal

Výpočty, kontroly, oponentury i texty připravily modely AI. „My“ znamená jednoho člověka a tyhle programy. Člověk vybírá otázky, schvaluje spuštění a rozhoduje, co se zveřejní. U žádné studie nemáme zapsáno, že by výpočet nebo čtení dat ověřil člověk. Studie neprošly recenzním řízením. Jak pracujeme, popisuje [web](https://vyzkum.kobliha.dev/jak-pracujeme/).

## Co čekat

- **Programy jsou ty, ze kterých vyšla čísla na webu.** Měnili jsme jen osobní cesty a věci nutné ke spuštění. U losování ve volbách jsme navíc vyňali jména dvou obcí, popisuje to jeho README. Kde program chybí, píše to README studie.
- **Nejde o uhlazenou knihovnu.** Komentáře a názvy jsou česky, programy psala AI pro jedno použití.
- **Plány jsou doslovné**, každé vynechané nebo upravené místo je v nich označené. „Majitel“ v nich znamená autora webu, „oponent“ jiný model AI. Odkazují i na interní zprávy a posudky, které tu nejsou.
- **Historie začíná zveřejněním.** Kdy který plán vznikl, píšeme podle původního soukromého úložiště.
- **Názvy složek v komentářích** mohou být původní: `sucho-autori` je `mapa-sucha`, `pisa-pisemka` je `dotaznik-pisa`, `stk-poradi` je `poradi-na-stk`, `skladky` je `konec-skladky`, `narozeniny-12-dni` je `narozeniny-o-dvanact-dni`, `vlaky-hranice` je `vlaky-pod-hranici`, `prvni-predpovedi` je `prvni-predpovedi-pocasi`, `meze` je `meze-v-krajine`, `poplatky-obci` je `poplatky-bez-vyhlasky`, `predpoved-zitra` je `predpoved-na-zitrek`.
- **Stažená data tu nejsou.** Programy je ukládají do složky `data/`, kterou git vynechává.

## Licence

**MIT + No Capture (MITNC-1.1)**, celý text je v souboru [LICENSE](LICENSE). Kód je veřejně dostupný, licence ale není schválená OSI. Vylučuje firmy vyvíjející AI, které splní podmínky v jejím oddílu 2.

Licence platí pro vlastní kód, plány, texty a výsledky v tomto úložišti. **Neplatí** pro:

- zdrojová data třetích stran, ta mají vlastní podmínky uvedené v README každé studie,
- `mraky-nad-spalenisti/vysledky/prelety.csv`: obsahuje informace pod [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada),
- číselné výsledky v `mapa-lodi/` (`vysledek*.json`, `kontrola_evropa.json`, `vysledky/`, `prepocet/**/*.md`, `oponent-vysledku/vypis-testu.txt`): spočítané i z hranic © EuroGeographics, jen pro nekomerční užití,
- převzatý kód: tři funkce v `mapa-lodi/tvary.py` pocházejí z PyPSA-Eur a zůstávají pod licencí MIT ([text](mapa-lodi/LICENSES/PyPSA-Eur-MIT.txt)).

## Našli jste chybu?

Kontakt je na [kobliha.dev](https://kobliha.dev). Opravu připíšeme ke studii i s datem.
