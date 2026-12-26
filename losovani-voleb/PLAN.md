# Losování ve volbách: plán (verze 4, 24. 12. 2026)

Stav: **hotovo, přebytek jedniček jsme nenašli** (`vysledky/VYSLEDEK.md`).

## Otázka
Dostává kandidátka úřadujícího starosty číslo 1 častěji, než odpovídá náhodě, když pořadí losuje úřad téže obce nebo městské části?

**Hlavní výpočet řekne jen, zda první místa odpovídají náhodě.** Důvod případné odchylky zkoumá až druhý krok.

## Data
Registry ČSÚ 2006–2026 (CC BY 4.0). Jen řádné volby, obce i městské části, aspoň dvě kandidátky, právě jedna se starostou. Losování je jeden volební obvod. 3 191 losování bez dvou předem známých obcí *[Při zveřejnění jména obou obcí v celém plánu vynechána.]*, 3 198 s nimi. Starostu určuje povolání kandidáta; vyloučit funkce ve sdruženích hasičů a podobných spolcích, ve statutárních městech počítat jen primátora.

## Hlavní výpočet: jediný
Počet prvních míst kandidátky starosty bez dvou předem známých obcí proti přesnému rozdělení náhody (pravděpodobnost 1/k v každém losování, k = počet zbylých kandidátek). Jednostranný test, hladina 5 %. K tomu odhad podílu nenáhodných losování s horní mezí 95 %.

| Výsledek | Závěr |
|---|---|
| p ≤ 0,05 | první místa neodpovídají náhodě; před zveřejněním nutný nezávislý přepočet |
| p > 0,05 | přebytek jsme nenašli (neznamená to, že losování bylo náhodné); uvést horní mez (při nulovém odhadu asi 1,33 %) |

## Vedlejší výpočty (hlavní závěr nemění)
- Totéž i s oběma předem známými obcemi.
- Tentýž úřad: losování pro sebe proti losování pro jiné obce.
- Soupeř s nejvíce zastupiteli z minulých voleb (od roku 2010, nerozhodné vynechat); přebytek na čísle 2.
- Po jednotlivých volbách, rok 2026 zvlášť.
- Pořadí podání jen jako popis měst, kde je známé.

## Druhý krok: proč (jen když hlavní výpočet vyjde p ≤ 0,05)
Dotaz podle zákona 106/1999 Sb. obcím a městským částem s vlastním losováním v roce 2026:
- všem, kde kandidátka starosty dostala číslo 1 (náhodou jich čekáme zhruba 79 ze 436),
- stejnému počtu náhodně vybraných ostatních (semínko 20261227).

Ptáme se obou skupin stejně: na datum a čas podání listin, protokol o losování a způsob losování. Dotaz nezmiňuje starostu.

**Předem daný test:** shoduje se celé pořadí čísel s pořadím podání? U pěti a více kandidátek vznikne taková shoda náhodou nejvýš v 1 ze 120 případů, takže číslování podle podání poznáme u každého úřadu zvlášť. Úřady s méně než pěti kandidátkami se uvedou odděleně.

Druhý krok se vyhodnotí, jen když rok 2026 sám vyjde p ≤ 0,05. Počítají se úřady s aspoň pěti listinami, které odpověděly. Ostatní úřady (bez jedničky) mají váhu: počet všech ostatních / počet těch, které odpověděly. Přebytek je vážený součet (jednička − 1/k). Zmizí, když po vyřazení číslujících úřadů klesne aspoň o dvě třetiny; zůstane, když klesne nejvýš o třetinu; jinak nerozhodnuto.

Rok 2026 sám odhalí manipulaci 2 % jen s pravděpodobností 23 %, 5 % se 71 %.

| Zjištění | Závěr |
|---|---|
| Po vyřazení úřadů, které číslovaly podle podání, přebytek jedniček v roce 2026 zmizí | nejspíš číslování, ne zvýhodňování; přesto porušení povinnosti losovat |
| Přebytek zůstane | číslování ho nevysvětluje; příčinu dál neurčujeme |
| Odpoví méně než 70 % obcí nebo je přebytek v roce 2026 příliš malý | nerozhodnuto |

Omezení: vysvětlí jen rok 2026. Starší doklady mohou být skartované.

## Pravidla
Kód a otisky dat se před během uloží do gitu a běží jednou. Zveřejnit jen souhrny, žádná jména měst ani osob jako podezřelá.

## Změny proti verzi 3
Čtyři nutné úpravy oponenta (`vysledky/OPONENTURA.md`), před zhlédnutím výsledku.

## Změny proti verzi 2
Přidán druhý krok, před zhlédnutím výsledku.

## Změny proti verzi 1
Všechny návrhy ze zkoušky, žádný po zhlédnutí výsledku. Verze 1 se mýlila v pravidlech pro rok 2026: losovalo se ještě postaru (§ 84 odst. 6 zákona 88/2024).
