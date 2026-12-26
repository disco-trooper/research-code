# Kolik lidí má v katalogu narozeniny posunuté o dvanáct dní?

English: [README.md](README.md)

Studie na webu: [vyzkum.kobliha.dev/studie/narozeniny-o-dvanact-dni/](https://vyzkum.kobliha.dev/studie/narozeniny-o-dvanact-dni/) · zastaveno, uzavřeno 24. 12. 2026

## Výsledek

Stejně jako na webu:

> Nevíme. Chyběl spolehlivý seznam správných dat, proti kterému by se katalog dal měřit.

| Potřeba | Vyšlo | Rozdíl |
|---|---|---|
| aspoň 300 použitelných lidí | asi 28 | chybělo přes devět desetin |

Aby podíl chyb něco znamenal, potřebovali jsme aspoň 300 lidí, u kterých správné datum bezpečně známe. Podle zkoušky by jich bylo asi 28, v nejlepším případě 155.

### Pravidla napsaná předem

Pět nejdůležitějších z dvanácti. Z ostatních tři neprošla, protože bylo málo případů, a dvě nešlo posoudit.

| Pravidlo | Vyšlo | Verdikt |
|---|---|---|
| V ostrém běhu aspoň 300 použitelných lidí | asi 28 | neprošlo |
| Záznam v katalogu aspoň u 95 % | 300 z 300 | prošlo |
| Dvojice dat ve slovníku sedí, špatných nejvýš 5 % | nesedí 4 z 12 | neprošlo |
| U lidí z ciziny posun nejvýš ve 2 případech | 3 z 25 | neprošlo |
| Umělá data vyjdou přesně | vyšla | prošlo |

### Co z toho neplyne

- Že katalog má data špatně. Hlavní podíl jsme nespočítali.
- Že chybovala knihovna nebo autoři slovníku.
- Nic o konkrétních lidech, jejich jména neuvádíme.

### Omezení

- Jeden doplňkový součet nám nepřímo naznačil směr výsledku. Z kódu i výstupu jsme ho odstranili a čísla neuvádíme. Případnou další studii by měl navrhnout někdo jiný.
- Druhá databáze, se kterou jsme srovnávali, nemusí být nezávislá. Druhé datum v ní může dopočítávat program.

## Co je ve složce

| Soubor | Obsah |
|---|---|
| `PLAN.md` | plán zkoušky |
| `kod/` | výběr osob, čtení slovníku a katalogu, zkouška; `hlavni.py` nikdy neběžel |
| `kod/test_umela.py` | zkouška na umělých záznamech |
| `vysledky/zkouska.json` | součty zkoušky |

**Kdy vznikl plán:** 24. 12. 2026 22:57, zkouška skončila týž večer. Časy jsou z původního soukromého úložiště. Tahle veřejná historie je mladší a sama to nedokazuje.

## Data

| Zdroj | Licence a podmínky |
|---|---|
| [BBLD](https://bbld.de), slovník baltských osobností | licenci neuvádí, obsah nešíříme |
| [GND](https://wiki.dnb.de/download/attachments/50759357/548.pdf), Německá národní knihovna | CC0 |
| [EEVA](https://utlib.ut.ee/eeva) | licenci jsme nenašli, obsah nešíříme |
| Wikidata | CC0 |

Staženo: 24. 12. 2026. Data se tu nešíří a licence tohoto úložiště pro ně neplatí.

## Jak výpočet spustit

Příkazy se spouštějí z této složky. Potřeba je [uv](https://docs.astral.sh/uv/).

```sh
cd kod
python test_umela.py                   # umělá data, sekundy
python 01_seznam.py && python 03_vedlejsi_seznamy.py && python 04_stahni_zkousku.py
python 05_zkouska.py
```

Stahování má pauzy a trvá hodiny. Prosíme, nezkracujte je.

## Co chybí a co se nedá zopakovat

- Stažené stránky ani seznam osob přiložené nejsou.
- Jeden doplňkový součet, který naznačoval směr výsledku, jsme z kódu i výstupu odstranili už před zveřejněním.
- Odhad asi 28 použitelných lidí je dopočet: 1 člověk z 300 ve zkoušce na celý seznam.

## Kdo to připravil a zkontroloval

- **Příprava:** Výpočty, kontroly i text připravily modely AI podle zadání autora.
- **Nezávislý přepočet:** Žádný. Studie skončila před hlavním výpočtem.
- **Oponent:** Návrh dostal posudek před zkouškou, ve složce studie ale samostatně uložený není.
- **Co ověřil člověk:** Zatím nemáme zapsáno, že by něco z této studie ověřil člověk vlastníma rukama.
