# Záleží u mapy sucha na tom, kdo ji zrovna kreslí?

English: [README.md](README.md)

Studie na webu: [vyzkum.kobliha.dev/studie/mapa-sucha/](https://vyzkum.kobliha.dev/studie/mapa-sucha/) · zastaveno, uzavřeno 24. 12. 2026

## Výsledek

Stejně jako na webu:

> Nevíme. Potřebovali jsme aspoň osm autorů s dost službami a našli jsme sedm.

| Potřeba | Vyšlo | Rozdíl |
|---|---|---|
| aspoň 8 autorů, kteří sloužili 40krát | 7 autorů | chyběl jeden autor |

Předem jsme si určili, že potřebujeme aspoň 8 lidí s 40 a více službami. Méně lidí by závěr o „lidech, kteří mapu kreslí“ neuneslo. Bylo jich 7. Osmý měl 32 služeb.

### Pravidla napsaná předem

Nejdůležitější z nich. Všechna ostatní prošla.

| Pravidlo | Vyšlo | Verdikt |
|---|---|---|
| Podpis přečtený z obrázku a z textu se liší nejvýš u 1 z 60 map | 0 | prošlo |
| Autor neznámý nejvýš v 5 % týdnů | 3,6 % | prošlo |
| Aspoň 300 střídání | 832 | prošlo |
| Aspoň 8 autorů s 40 službami | 7 | neprošlo |
| Falešných poplachů nejvýš 8 % | 6,3 % | prošlo |
| Zachytitelný rozdíl nejvýš 2 body | 0,8 | prošlo |

### Co z toho neplyne

- Že na autorovi nezáleží. Hlavní výpočet neproběhl.
- Že na autorovi záleží. Ani náznak jsme neviděli, protože jsme se nedívali.
- Nic o jednotlivých autorech. Jejich odchylky ani počty služeb podle jména nezveřejňujeme.

### Omezení

- Podpis může patřit jednomu z dvojice, která mapu připravovala. Kdo ji opravdu kreslil, se z něj nepozná.
- Mapy v archivu nejsou z doby vydání, podpis do nich mohla doplnit databáze.
- 596 týdnů s jediným jménem v souhrnu nemá podpis stažený. V 80 kontrolovaných týdnech souhlasil vždy.

## Co je ve složce

| Soubor | Obsah |
|---|---|
| `zkouska-1/` | první plán, tehdejší programy a výsledek (53 ze 100 týdnů) |
| `PLAN.md` | druhý plán, autor podle podpisu na mapě |
| `kod/` | programy druhé zkoušky; `hlavni.py` na skutečném rozpisu nikdy neběžel |
| `vysledky/zkouska-2.json` | souhrnná čísla druhé zkoušky |

**Kdy vznikl plán:** první plán (`zkouska-1/PLAN.md`) 24. 12. 2026 21:19, první zkouška skončila 22:15; druhý plán (`PLAN.md`) 22:22, druhá zkouška 22:59. Časy jsou z původního soukromého úložiště. Tahle veřejná historie je mladší a sama to nedokazuje.

## Data

| Zdroj | Licence a podmínky |
|---|---|
| [U.S. Drought Monitor](https://droughtmonitor.unl.edu/) | The U.S. Drought Monitor is jointly produced by the National Drought Mitigation Center at the University of Nebraska-Lincoln, the U.S. Department of Agriculture, the National Oceanic and Atmospheric Administration and NASA. Data courtesy of NDMC. |
| [NOAA nClimGrid-Daily](https://doi.org/10.25921/c4gt-r169) | NOAA, bez omezení, žádá citaci |

Staženo: 24. 12. 2026. Data se tu nešíří a licence tohoto úložiště pro ně neplatí.

## Jak výpočet spustit

Příkazy se spouštějí z této složky. Potřeba je [uv](https://docs.astral.sh/uv/).

```sh
mkdir -p zkouska-1/data
python zkouska-1/kod/stahni.py jmena   # stejně pak mapa, pocasi, podpisy
uv run --no-project --with numpy --with numba python zkouska-1/kod/zkouska.py
cp -R zkouska-1/data data              # druhá zkouška navazuje na podpisy z první
python kod/stahni.py podpisy
uv run --no-project --with numpy --with numba python kod/zkouska.py
```

Potřebuje `pdftotext`, `pdftoppm` a `tesseract`.

## Co chybí a co se nedá zopakovat

- **Jména autorů map, jejich rozpis a počty služeb jednotlivých lidí podle jména** nezveřejňujeme. Programy je při běhu stáhnou z veřejného webu do `data/`.
- Hlavní výsledek nikdo nespočítal.

## Kdo to připravil a zkontroloval

- **Příprava:** Výpočty, kontroly i text připravily modely AI podle zadání autora.
- **Nezávislý přepočet:** Žádný. Studie skončila před hlavním výpočtem, není co přepočítávat.
- **Oponent:** Ve složce studie není samostatný posudek uložený.
- **Co ověřil člověk:** Zatím nemáme zapsáno, že by něco z této studie ověřil člověk vlastníma rukama.
