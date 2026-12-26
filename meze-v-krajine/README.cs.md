# Kolik kilometrů mezí zmizelo z české krajiny?

English: [README.md](README.md)

Studie na webu: [vyzkum.kobliha.dev/studie/meze-v-krajine/](https://vyzkum.kobliha.dev/studie/meze-v-krajine/) · zastaveno, uzavřeno 24. 12. 2026

## Výsledek

Stejně jako na webu:

> Nevíme. Na starých snímcích jsme úzké meze nenacházeli dost spolehlivě. A u čísel, která se běžně uvádějí, jsme nenašli, jak vznikla.

| Potřeba | Vyšlo | Rozdíl |
|---|---|---|
| najít aspoň 70 % mezí | nalezeno 61 % | chybělo 9 bodů |

Do starých leteckých snímků jsme vložili 50 umělých mezí širokých 2 m a zkusili je najít. Kdo jich najde méně než 70 %, tomu se skutečné meze ztrácejí taky. Našli jsme 61 %.

### Pravidla napsaná předem

| Pravidlo | Vyšlo | Verdikt |
|---|---|---|
| Nalezeno aspoň 70 % umělých mezí širokých 2 m | 61 % | neprošlo |
| Nalezeno aspoň 60 % mezí, které stojí dodnes | 62 % | prošlo |
| Za mez se omylem označí nejvýš 10 % pouhých hranic polí | 6 % | prošlo |
| Dvě značení se v délce liší nejvýš o 40 % | 7,7 % | prošlo |
| Srovnávaná čísla počítají totéž | různá období, chybí definice | neprošlo |

### Co z toho neplyne

- Že mezí zmizelo málo. Kolik jich ubylo, jsme nezměřili.
- Že je 800 000 km vymyšlené číslo. Jen jsme nenašli, z čeho vzniklo.
- Nic o vlivu mezí na sucho nebo půdu.

### Omezení

- Oba průchody dělal stejný model AI. Shoda říká, že postup jde zopakovat, ne že je správný.
- Umělé meze mohly být méně výrazné než skutečné. Jejich kontrast pochází z mezí, které na starém snímku nemusí ležet přesně tam, kde dnes.
- Původní text k číslu 49 000 km jsme neviděli, známe ho z citace.

## Co je ve složce

| Soubor | Obsah |
|---|---|
| `PLAN.md`, `PRAVIDLA.md` | plán zkoušky a pravidla značení |
| `kod/` | losování čtverců, umělé meze, listy ke značení, vyhodnocení |
| `vysledky/znacky_A.txt`, `znacky_B.txt` | značky obou průchodů |
| `vysledky/losovani.csv`, `vyber.csv` | vylosované čtverce a důvody odmítnutí |
| `vysledky/vysledky.json`, `citlivost.json` | vyhodnocení a doplňkové kontroly |
| `vysledky/klic.sha256` | otisky klíče před značením |

**Kdy vznikl plán:** `PLAN.md` 24. 12. 2026 16:51, pravidla značení (`PRAVIDLA.md`) 16:57 a 17:12, vyhodnocení 17:32. Řádek „Stav“ přibyl po výsledku. Časy jsou z původního soukromého úložiště. Tahle veřejná historie je mladší a sama to nedokazuje.

## Data

| Zdroj | Licence a podmínky |
|---|---|
| [Historická ortofotomapa](https://geoportal.gov.cz/) | CENIA, CC BY 4.0 |
| [Ortofoto a výškový model DMR 5G](https://geoportal.cuzk.cz/) | ČÚZK, CC BY 4.0 |
| LPIS, evidence krajinných prvků k 31. 12. 2023 | Ministerstvo zemědělství; licenci jsme neověřili |

Staženo: 24. 12. 2026. Data se tu nešíří a licence tohoto úložiště pro ně neplatí.

## Jak výpočet spustit

Příkazy se spouštějí z této složky. Potřeba je [uv](https://docs.astral.sh/uv/).

```sh
for s in 01_losovani 03a_dochovane 03b_umele; do uv run --project kod kod/$s.py; done
uv run --project kod kod/03c_listy.py A   # totéž pro B, pak se listy značí
uv run --project kod kod/04_vyhodnoceni.py
```

LPIS se stahuje ručně do `data/evp_*/`.

## Co chybí a co se nedá zopakovat

- **Výřezy snímků a klíč zkušebních oken** přiložené nejsou, klíč obsahuje polohy z LPIS s neověřenou licencí. Bez klíče `04_vyhodnoceni.py` neběží. S původním klíčem dá `vysledky.json` přesně tak, jak je tady.
- Značil model AI. Nové značení může dopadnout jinak.
- Kolik mezí ve čtvercích vyšlo, jsme nesečetli.

## Kdo to připravil a zkontroloval

- **Příprava:** Výpočty, kontroly i text připravily modely AI podle zadání autora.
- **Nezávislý přepočet:** Žádný. Studie skončila před hlavním výpočtem.
- **Oponent:** Ve složce studie není samostatný posudek uložený.
- **Co ověřil člověk:** Zatím nemáme zapsáno, že by něco z této studie ověřil člověk vlastníma rukama.
