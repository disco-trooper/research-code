# Zlepšila se předpověď deště dřív, než přišly počítače?

English: [README.md](README.md)

Studie na webu: [vyzkum.kobliha.dev/studie/predpoved-na-zitrek/](https://vyzkum.kobliha.dev/studie/predpoved-na-zitrek/) · dopočítáno, uzavřeno 26. 12. 2026

## Výsledek

Stejně jako na webu:

> Nevíme. Ani 84 tisíc předpovědí to nerozhodlo.

| Potřeba | Vyšlo | Rozdíl |
|---|---|---|
| aspoň 3 body, rozmezí nad nulou | +1,2 bodu, možná −0,7 až +3,0 | nerozhodnuto |

Za zlepšení jsme předem považovali aspoň 3 body, a to s rozmezím celým nad nulou. Vyšlo +1,2 bodu s rozmezím −0,7 až +3,0. Body říkají, o kolik procent menší chybu měl úřad než jednoduché pravidlo.

### Co z toho neplyne

- Že se předpověď nezlepšila.
- Nic o teplotě, větru a výstrahách.
- Nic o jiných úřadech nebo o celých USA.

### Omezení

- **Žádný člověk čtení neověřil, i když to plán žádal.** Až po výsledku jsme kontrolu 100 políček svěřili dvěma jazykovým modelům různých firem. První měl 3 chyby, druhý 2, povolené byly nejvýš 3. Za chybu se počítá i políčko, které model nerozhodl.
- Omyl, který by udělaly všechny modely stejně, tím neodhalíme.

## Co je ve složce

| Soubor | Obsah |
|---|---|
| `PLAN.md`, `PLAN-2.md` | první a druhý plán s dodatky |
| `PRAVIDLA-CTENI.md`, `POKYN-CTENAR-*.md` | pravidla čtení a pokyny, podle kterých listy četly jazykové modely |
| `kod/ostry.py`, `kod/meritko2.py` | ostrý běh a měřítko |
| `kod/` | stažení, rozpoznání textu, dávky, třetí čtení, umělé předpovědi |
| `vysledky/cteni-ostre.csv.gz` | všech 84 360 políček: program, druhé, třetí a konečné čtení |
| `vysledky/VYSLEDEK-2.json`, `ostry-meze.json` | výsledek a meze |
| `vysledky/cteni-modely/` | kontrola 100 políček a 30 sporných dvěma modely |
| `prepocet/`, `oponent/` | nezávislý přepočet a testy oponenta |
| `losovani*.csv`, `poradi.csv` | vylosované listy a jejich pořadí |

**Kdy vznikl plán:** první plán 25. 12. 2026 23:30, zastaven; druhý (`PLAN-2.md`) 26. 12. 1:26, opravy po posudku 1:59, dodatky do 7:49, potom výpočet. Poslední dodatek o náhradě člověka dvěma modely vznikl až po výsledku a sám to říká. Časy jsou z původního soukromého úložiště. Tahle veřejná historie je mladší a sama to nedokazuje.

## Data

| Zdroj | Licence a podmínky |
|---|---|
| [Denní mapy počasí](https://library.noaa.gov/weather-climate/daily-weather-maps) | knihovna NOAA, volné dílo vlády USA. Data jsme upravili a NOAA za úpravy ani za náš výklad neodpovídá. |
| [GHCN-Daily](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily) | NOAA. CC0 podle [katalogu data.gov](https://catalog.data.gov/dataset/global-historical-climatology-network-daily-ghcn-daily-version-3), záznam NCEI žádá citaci: Menne, M. J. a kol. (2012): Global Historical Climatology Network – Daily, verze 3. https://doi.org/10.7289/V5D21VHZ |

Staženo: 25. a 26. 12. 2026. Data se tu nešíří a licence tohoto úložiště pro ně neplatí.

## Jak výpočet spustit

Příkazy se spouštějí z této složky. Potřeba je [uv](https://docs.astral.sh/uv/).

```sh
K='uv run --with rapidfuzz --with numpy --with pillow python'
shasum -a 256 -c vysledky/otisky-po-oprave.txt   # programy jsou ty, které běžely
$K kod/zkus_pravidla.py                          # zkouška pravidel čtení na 42 větách
$K kod/ostry.py 31                               # potřebuje celou složku data/plny
```

Celý postup od začátku: `kod/priprava.py` stáhne listy a rozpozná text (potřebuje macOS, `vision.swift` přeložený příkazem `swiftc` do `data/nastroje/vision`, `ddjvu` v `data/nastroje/dj/bin/` a `tesseract`), `kod/davky.py` připraví dávky, `kod/cti3.sh` třetí čtení.

## Co chybí a co se nedá zopakovat

- **Obrázky listů a soubory jednotlivých čtení** přiložené nejsou (přes 25 GB). Konečná čtení všech políček v `cteni-ostre.csv.gz` jsou, `ostry.py` je ale sám nenačte.
- Čtení jazykovými modely nemusí napodruhé vyjít stejně.
- Pokyn a výstupy druhého čtenáře z první zkoušky přiložené nejsou, první plán na ně jen odkazuje.
- Žádný člověk čtení neověřil. Soubor `VYSLEDEK-2.json` proto výsledek označuje za předběžný.

## Kdo to připravil a zkontroloval

- **Příprava:** Výpočty, kontroly i text připravily modely AI podle zadání autora.
- **Nezávislý přepočet:** Souhlasí. Druhý program na výpočet, napsaný jen podle plánu, dal +1,1 bodu a stejný závěr.
- **Oponent:** Také AI. Verdikt: obstojí po úpravě textu. Zveřejnění podmínil kontrolou člověkem, ta neproběhla.
- **Co ověřil člověk:** Nic. Žádný člověk čtení neověřil, i když to plán žádal.
