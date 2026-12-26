# Zavře se skládka, kdy provozovatel hlásil? Plán (verze 1, 24. 12. 2026)

Zapsáno a commitnuto před otevřením dat zkoušky. Předem jsem četl jen návrh, posudek a podmínky užití. Čísla o datech níže pocházejí od navrhovatele a oponenta. Spočítal jsem jen, jak často by jednotlivé meze zastavila náhoda.

## Otázka
Americké skládky každý rok hlásí úřadu EPA „odhadovaný rok uzavření“. Kolik z těch, které v roce 2011 ohlásily konec v letech 2012–2021, přestalo přijímat odpad nejpozději rok po ohlášeném roce?

Nejdřív se musí zjistit, **co ten rok znamená**. Podle toho se otázka pojmenuje, viz pravidlo P1. Sledujeme jen hospodářskou a provozní stránku.

## Data a podmínky užití
- [EPA Envirofacts](https://www.epa.gov/enviro/envirofacts-data-service-api), výkazy skládek 2010–2023: rok uzavření, otevřená ano/ne, kapacita, navezené tuny, vlastník. Data EPA jsou [podle její licence](https://edg.epa.gov/data/EPA_Data_License.html) zpravidla volná (public domain). Bereme jen tyto údaje, jeden proud, pauza aspoň 1 s. Jde o malé tabulky (řádově 1 240 skládek ročně), ne o hromadné stahování.
- Povolení, plány a výroční zprávy jednotlivých států z let 2009–2013. Podmínky se u každého webu ověří; dokumenty zůstanou mimo git, zapíšeme jen odkaz a krátký závěr. Co web blokuje, hledáme jen ručně v prohlížeči, bez captchy.

## Výběr
1. Výkaz za rok 2011, skládka otevřená, ohlášený konec 2012–2021. Navrhovatel počítal i rok 2022 (celkem 204 skládek). Ten vynecháváme: data končí rokem 2023 a zastavení „do roka po termínu“ dokládají až tuny v druhém roce po něm.
2. Vypadne skládka bez navezených tun v roce 2011 (už tehdy stála).
3. Pořadí pro ruční kontroly určí otisk SHA-256 textu `20261224:` + číslo skládky. Prvních 20 slouží k ověření významu, prvních 40 k ověření chybovosti. Nenalezená skládka se nenahrazuje.

## Jediný hlavní test
- **Přestala přijímat:** v druhém roce po termínu navezla nejvýš 1 % tun roku 2011, nebo ji už dřívější výkaz označil za zavřenou a pozdější tuny to nevyvracejí. Pole „poslední rok příjmu odpadu“ se nepoužije, u otevřených skládek jen opisuje odhad.
- **Výsledek:** podíl *p* takových skládek, 95% interval zvětšený podle toho, že víc skládek patří jednomu vlastníkovi.

| 95% interval | Závěr |
|---|---|
| celý nad 75 % | rok se obvykle naplní |
| celý pod 50 % | rok se většinou nenaplní |
| jinak | mezi tím, nebo nerozhodnuto; uvede se jen podíl a interval |

Skládky s neznámým stavem se započtou jednou všechny jako zavřené, podruhé všechny jako otevřené. Závěr platí, jen když vyjde stejně oběma způsoby.

**Rozšíření, nebo špatný odhad?** Skládky, které jely dál, se popisně rozdělí: (a) hlášená kapacita do druhého roku po termínu vzrostla aspoň o 5 % = rozšíření, (b) nevzrostla = přestřelený odhad tempa nebo jiný důvod, (c) nelze určit. Hlavní závěr se tím nemění. Růst kapacity může být i přepočet, proto se 20 případů ověří v povoleních až v ostrém běhu.

## Falešné testy
- **F1, zavřené skládky:** skládky, které už výkaz za rok 2011 vedl jako zavřené s koncem do roku 2009, nemají mít tuny v letech 2011–2013.
- **F2, otevřené skládky:** skládky otevřené v roce 2011 mají mít za rok 2011 kladné tuny.
- **F3, umělá data:** hlavní kód musí najít předem vložený podíl a interval ho musí správně pokrývat.
- V ostrém běhu navíc skládky s termínem po roce 2050: zavírat se skoro neměly. Ve zkoušce se tento test nepočítá, odhalil by skutečná zavření.

## Nejsilnější jiné vysvětlení
Rok není slib ani předpověď konce, jen okamžik, kdy se zaplní dnes povolené místo. Další místo se běžně povolí. „Nesplnění“ pak neříká nic o poctivosti ani umění odhadu. Proto P1 rozhoduje jako první.

## Nezávislé potvrzení
Stav skládky v registru nebo seznamu jejího státu, ne z EPA. Ve zkoušce se zjišťuje jen, zda záznam existuje a má vyplněný stav, **ne jaký**. Srovnání stavu patří až do ostrého běhu. Ohlášené roky ve státních zprávách jsou od téhož provozovatele, za potvrzení se nepočítají.

## Zakrytí při zkoušce
Kód čte pozdější výkazy, ale vypíše jen souhrnnou úplnost: u kolika skládek lze stav určit, bez rozpisu proč a bez čísel skládek. Nevypíše počet zavřených, zmizelých ani změny kapacity. V dokumentech čteme jen vydání 2009–2013. Uvidím-li skutečný stav omylem, zapíšu to do výsledku zkoušky.

## Pravidla POKRAČOVAT / ZASTAVIT
Pokračuje se, jen když projdou všechna. „Náhoda“ = jak často by mez zastavila studii, která je ve skutečnosti v pořádku; předpoklad je v závorce.

| # | Zastavit, když | Proč právě tato mez | Náhoda |
|---|---|---|---|
| P1a | význam roku lze určit u méně než **14 z 20** skládek | z menšího počtu nejde poznat převaha | 2,2 % (určit jde 85 %) |
| P1b | žádný význam nemá aspoň **70 %** určených, nebo převáží „něco jiného“ | při pestřejším významu by podíl *p* míchal různé věci; 70 % je víc než dvojnásobek zbytku | 0,2–1,7 % podle počtu určených (pravý podíl 90 %) |
| P2 | stav v druhém roce po termínu nelze určit u více než **10 %** skládek | víc neznámých by samo posunulo podíl o víc než 10 bodů | 0,1 % (chybí 5 %); 13 % (chybí 8 %) |
| P3 | kapacita chybí v roce 2011 nebo ve všech výkazech od roku termínu do druhého roku po něm u více než **15 %** určitelných | jinak nejde oddělit rozšíření | 0,1 % (chybí 8 %) |
| P4 | tuny roku 2011 lze srovnat se státním dokladem u méně než **25 ze 40**, nebo se u více než **15 %** srovnaných liší o víc než 25 % | tuny rozhodují o zavření; 25 % pokryje převody jednotek a jiný účetní rok | počet 0,3 % (dohledat jde 80 %); neshody 0,3–3,4 % (chybovost 5 %) |
| P5 | F1: tuny má více než **5 %** zavřených; F2: tuny chybí u více než **5 %** otevřených | chyba nad 5 bodů by byla srovnatelná s nejistotou odhadu | pod 0,1 % (chybovost 2 %) |
| P6 | nejmenší zachytitelný rozdíl od 50 % je víc než **15 bodů** (síla 80 %, podobnost v rámci vlastníka 0,2) | jinak by test nerozlišil ani polovinu od dvou třetin | 0 %, plyne ze složení vzorku |
| P7 | nezávislý státní záznam se stavem existuje u méně než **15 z 20** | bez něj by výsledek stál jen na hlášení provozovatele | 1,1 % (záznam má 90 %) |
| P8 | F3: 95% interval pokryje pravdu v méně než **92 %** z 1 000 pokusů, nebo se vložený podíl mine v průměru o víc než 1 bod | interval má dělat, co slibuje | pod 0,1 % |

Celkem by bezvadnou studii náhoda zastavila zhruba v 5–9 % případů. P4 je přísnější než návrh (20 skládek, 3 neshody), protože oponent ukázal, že ten by chybovost 10 % většinou propustil. I těchto 40 odhalí chybovost 20 % asi ze 71 %, chybovost 10 % jen z 10 %. To zůstane slabinou.

**Jak se určí význam (P1).** V dokladu z let 2009–2013 hledáme rok konce nebo zbývající kapacitu a tempo. Hlášený rok přiřadíme významu, s jehož rokem souhlasí nejvýš o 2 roky:
- **A** zaplnění tehdy povolené kapacity (i dosud nepostavených částí)
- **B** celková kapacita včetně plánovaného, ještě nepovoleného rozšíření
- **C** jen už postavené části
- **D** něco jiného: konec smlouvy, licence, rozhodnutí vlastníka
- **N** nelze určit, doklad nenalezen nebo žádný rok nesouhlasí

Když se A a B neliší, protože se rozšíření neplánuje, počítá se A. Když souhlasí víc různých významů, platí N. Na jednu skládku nejvýš 30 minut.

- **Převáží A nebo C:** otázka ostrého běhu zní „Jak často zaplnění povoleného (postaveného) místa znamená konec skládky?“ Slova slib a chybná předpověď se nepoužijí.
- **Převáží B:** platí původní otázka.
- **Jinak:** ZASTAVIT.

## Co závěr nesmí říct
- že provozovatelé lhali nebo slíbili konec,
- že totéž platí pro malé skládky, které EPA nehlásí, nebo pro termíny po roce 2021,
- že rozšíření bylo správné či špatné, nic o zdraví ani přírodě,
- že skládka zavřela, protože zmizela z tabulky.

Pravidla se po commitu nemění. Každá odchylka se zapíše do `vysledky/ZKOUSKA.md`. Ostrý běh čeká na soubor `SCHVALENO`.
