# Vytáhne si starosta jedničku, když losuje jeho vlastní úřad?

English: [README.md](README.md)

Studie na webu: [vyzkum.kobliha.dev/studie/losovani-voleb/](https://vyzkum.kobliha.dev/studie/losovani-voleb/) · dopočítáno, uzavřeno 24. 12. 2026

## Výsledek

Stejně jako na webu:

> Přebytek jedniček jsme nenašli. Že bylo poctivé každé jednotlivé losování, to neznamená.

| Potřeba | Vyšlo | Rozdíl |
|---|---|---|
| aspoň 578 prvních míst | 562 | chybělo 16 |

Levý okraj je čistá náhoda, tedy 542 prvních míst. Teprve od 578 by to náhoda vyrobila nejvýš v pěti případech ze sta. Úřadující starostové jich měli 562.

### Pravidla napsaná předem

Zkouška na začátku ověřovala, jestli se na registry dá spolehnout. Tři podmínky prošly, čtvrtá ne, a otázka se proto zúžila: neptáme se proč, jen zda.

| Pravidlo | Vyšlo | Verdikt |
|---|---|---|
| Aspoň 90 ze 100 starostů rozpoznáno správně | 98 | prošlo |
| S registrem nesouhlasí nejvýš 5 % protokolů | 0 z 25 | prošlo |
| Aspoň 2 400 použitelných losování | 3 127 | prošlo |
| Pořadí podání listin známé aspoň u 15 z 50 měst | 8 | neprošlo |

### Co z toho neplyne

- Že každé losování bylo náhodné. Jednotlivé případy v celku zaniknou.
- Nic o konkrétní obci ani o konkrétním člověku. Jména nezveřejňujeme, protože z těchto dat nikoho podezírat nejde.
- Nic o tom, kolik hlasů první místo přinese.

### Omezení

- Nevíme, kolik starostů pravidlo přehlédlo. U 452 losování žádného nenašlo; část z nich nejspíš nekandidovala.
- Rok 2026 sám vyšel vysoko, 96 jedniček proti čekaným 79. Je to jeden z 12 vedlejších testů a závěr nemění.
- Mimořádné volby jsme vynechali.

## Co je ve složce

| Soubor | Obsah |
|---|---|
| `PLAN.md` | konečný plán |
| `kod/hlavni.py`, `kod/starosta.py`, `kod/spolecne.py` | hlavní výpočet a rozpoznání úřadujícího starosty |
| `kod/01` až `kod/13` | stažení registrů a zkouška dat |
| `vysledky/hlavni_vysledek.json` | výsledek jediného ostrého běhu |
| `vysledky/zamek_hlavni.json` | otisky dat a původních programů před během |
| ostatní `vysledky/*.json` | zkouška: počty, simulace, porovnání s protokoly |

**Kdy vznikl plán:** 24. 12. 2026 16:04; čtvrtá, konečná verze 17:36, výpočet 17:44. `PLAN.md` je konečná verze, změny proti předchozím popisuje na konci. Řádek „Stav“ přibyl po výsledku. Časy jsou z původního soukromého úložiště. Tahle veřejná historie je mladší a sama to nedokazuje.

## Data

| Zdroj | Licence a podmínky |
|---|---|
| [Volební registry a číselníky ČSÚ](https://www.volby.cz/opendata/opendata.htm), 2006–2026 | ČSÚ, CC BY 4.0 |

Staženo: 24. 12. 2026. Data se tu nešíří a licence tohoto úložiště pro ně neplatí.

## Jak výpočet spustit

Příkazy se spouštějí z této složky. Potřeba je [uv](https://docs.astral.sh/uv/).

```sh
bash kod/01_stahni.sh
uv run --project kod kod/hlavni.py --test
```

Ostrý běh se podruhé nespustí, výsledek už existuje. Kdo ho chce zopakovat, smaže `vysledky/hlavni_vysledek.json` a `vysledky/zamek_hlavni.json`, spustí `kod/hlavni.py --zamek`, nový zámek uloží do gitu a pak spustí `kod/hlavni.py --ostry`.

## Co chybí a co se nedá zopakovat

- **Jména dvou předem známých obcí** nezveřejňujeme, hlavní výpočet je vynechává. Bez nich program spočítá 3 198 losování a 567 jedniček (p = 0,13), tedy vedlejší výpočet, který je i v `hlavni_vysledek.json`. Se jmény v souboru `data/zname_obce.json` vyjde zveřejněných 562 z 3 191.
- Pět programů (`02`, `03`, `07`, `12` a `hlavni.py`) se proto v pár řádcích liší od těch, které běžely. V zámku je z nich jen `hlavni.py`, jeho otisk tedy nesedí. Program 07 čte pořadová čísla pro druhé kolo hledání z `data/nejiste.txt`, který přiložený není (čísla na jednom řádku, oddělená mezerou).
- **Ověření** 100 starostů a protokolů z 50 měst dělal model AI: tabulky obsahují jména lidí a obcí, zveřejněné jsou jen součty. Programy 04 a 07 volaly vyhledávač, jehož výsledky se mění.

## Kdo to připravil a zkontroloval

- **Příprava:** Výpočty, kontroly i text připravily modely AI podle zadání autora.
- **Nezávislý přepočet:** Druhý program výsledek nepřepočítával, plán to žádal jen u nálezu. Kód prošel zkouškou s náhodnými čísly.
- **Oponent:** Verdikt před spuštěním: spustit po úpravách. Čtyři nutné úpravy jsou v plánu.
- **Co ověřil člověk:** Zatím nemáme zapsáno, že by něco z této studie ověřil člověk vlastníma rukama.
