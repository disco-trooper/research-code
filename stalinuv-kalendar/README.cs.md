# Řídilo se počasí Stalinovým šestidenním týdnem?

English: [README.md](README.md)

Studie na webu: [vyzkum.kobliha.dev/studie/stalinuv-kalendar/](https://vyzkum.kobliha.dev/studie/stalinuv-kalendar/) · dopočítáno, uzavřeno 24. 12. 2026

## Výsledek

Stejně jako na webu:

> Nenašli jsme nic. Ve dnech společného volna nebyly teploty ve velkých sovětských městech průkazně jiné než jindy.

| Potřeba | Vyšlo | Rozdíl |
|---|---|---|
| rozdíl aspoň 0,068 °C | 0,037 °C | chybělo 0,031 °C |

Za nález jsme předem považovali jen rozdíl, jaký by náhodně posunutý kalendář vyrobil nejvýš v 5 % případů. Vyšlo to na 0,068 °C. Naměřili jsme 0,037 °C, takový rozdíl umí vyrobit i náhoda. Rozdíl je záporný, na čáře ukazujeme jen jeho velikost.

### Pravidla napsaná předem

Čtyři podmínky, za kterých se vůbec smělo počítat. Zkouška přitom skutečné dny volna mazala hned po načtení, aby nikdo neviděl výsledek předem.

| Pravidlo | Vyšlo | Verdikt |
|---|---|---|
| Aspoň 20 průmyslových a 10 odlehlých stanic | 28 a 100 | prošlo |
| Chyba průmyslové skupiny nejvýš 0,05 °C | 0,0345 °C | prošlo |
| Uměle vložených 0,1 °C výpočet zase najde | 0,1002 °C | prošlo |
| Dny v archivu nejsou posunuté | posun nula všude, kde bylo dost dat | prošlo |

### Co z toho neplyne

- Že volno na počasí nemělo vůbec žádný vliv. Malý nebo rozředěný vliv test nevylučuje.
- Že továrny ve dnech volna stály. 25,8 % průmyslových dělníků pracovalo k 1. 7. 1935 v nepřetržitém provozu.
- Nic o sporu, zda dnešní víkendy mění počasí.

### Omezení

- Jen 7 z 28 městských stanic leží u místa těžkého průmyslu. Jde spíš o velká města než o hutě.
- Posun dnů jsme proti hodinovým hlášením ověřili u 19 z 28 městských stanic.
- Dva přesunuté dny volna (30. 12. 1935 a 24. 6. 1938) výpočet nezohlednil. Je to dva z více než 500 dnů.

## Co je ve složce

| Soubor | Obsah |
|---|---|
| `PLAN.md` | konečný plán |
| `kod/00` až `kod/04` | stažení, výběr stanic, kontrola dnů, zkouška se zakrytým výsledkem |
| `kod/05_hlavni.py` | hlavní výpočet |
| `kod/oponent/` | vlastní program oponenta ke zkoušce a jeho výpis |
| `data/seznam_stanic.csv` | zmrazený seznam stanic, na jehož otisk se plán odkazuje |
| `vysledky/` | výsledek, zkouška, kontrola dnů a otisky |

**Kdy vznikl plán:** 24. 12. 2026 16:04; třetí, konečná verze 16:26, výpočet 16:30. Řádek „Stav“ přibyl po výsledku. Časy jsou z původního soukromého úložiště. Tahle veřejná historie je mladší a sama to nedokazuje.

## Data

| Zdroj | Licence a podmínky |
|---|---|
| [GHCN-Daily](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily) | NOAA. CC0 podle [katalogu data.gov](https://catalog.data.gov/dataset/global-historical-climatology-network-daily-ghcn-daily-version-3), záznam NCEI žádá citaci: Menne, M. J. a kol. (2012): Global Historical Climatology Network – Daily, verze 3. https://doi.org/10.7289/V5D21VHZ |
| [ISD, hodinová hlášení](https://www.ncei.noaa.gov/products/land-based-station/integrated-surface-database) | NOAA; podmínky ověřte u zdroje |
| [GeoNames cities500](https://download.geonames.org/export/dump/), polohy měst | CC BY 4.0 |

Staženo: 24. 12. 2026. Data se tu nešíří, kromě seznamu stanic (NOAA; GeoNames, CC BY 4.0, upraveno), a licence tohoto úložiště pro ně neplatí.

## Jak výpočet spustit

Příkazy se spouštějí z této složky. Potřeba je [uv](https://docs.astral.sh/uv/).

```sh
sh kod/spust.sh          # stažení a zkouška; GeoNames viz poznámka v souboru
rm vysledky/hlavni.json  # jinak program podruhé běžet odmítne
uv run --project kod kod/05_hlavni.py --ostry
```

Se stejnými daty dá výpočet týž soubor. NOAA data průběžně opravuje, s novým stažením proto program ohlásí změněné soubory a chce nový zámek (`--zamek`).

## Co chybí a co se nedá zopakovat

- Dobové prameny k výběru měst nejsou přiložené, citace je v `kod/02_seznam.py`.
- Samotný konečný výsledek druhý program nepřepočítal, oponent přepočítal zkoušku.

## Kdo to připravil a zkontroloval

- **Příprava:** Výpočty, kontroly i text připravily modely AI podle zadání autora.
- **Nezávislý přepočet:** Oponent před spuštěním přepočítal vlastním programem zkoušku: chybu, vložený rozdíl i falešné poplachy. Samotný konečný výsledek druhým programem přepočítaný není, plán to žádal jen u nálezu.
- **Oponent:** Verdikt před spuštěním: spustit po úpravách. Všech šest úprav je v plánu.
- **Co ověřil člověk:** Zatím nemáme zapsáno, že by něco z této studie ověřil člověk vlastníma rukama.
