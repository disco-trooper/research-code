# Změní velký lesní požár na roky oblačnost nad spálenou zemí?

English: [README.md](README.md)

Studie na webu: [vyzkum.kobliha.dev/studie/mraky-nad-spalenisti/](https://vyzkum.kobliha.dev/studie/mraky-nad-spalenisti/) · zastaveno, uzavřeno 24. 12. 2026

## Výsledek

Stejně jako na webu:

> Nevíme. Družice se nad černou zemí může mýlit a nenašli jsme dost přesný způsob, jak to ověřit.

| Potřeba | Vyšlo | Rozdíl |
|---|---|---|
| přesnost aspoň ±1 bod | ±1,3 bodu v nejlepším případě | nepřesné o třetinu víc, než smělo být |

Chybu družice bylo potřeba omezit aspoň na ±1 bod. I za nejpříznivějších předpokladů by to šlo jen na ±1,3 bodu, za opatrných na ±4,1. Tečka ukazuje ten nejlepší případ: 1 ÷ 1,3.

### Pravidla napsaná předem

Plán měl pět důvodů ke konci. Tenhle nastal první, ostatní kroky už se nedělaly.

| Pravidlo | Vyšlo | Verdikt |
|---|---|---|
| Existuje nezávislé měření, které chybu omezí aspoň na ±1 bod | ±1,3 | neprošlo |

### Co z toho neplyne

- Že požáry oblačnost nemění.
- Že družicová měření mraků jsou špatná. Jen je v tomhle případě neumíme nezávisle ověřit.

### Omezení

- Neshoda obou družic 10 % je předpoklad, ne měření.
- Počítali jsme okolí 30–60 km od spáleniště, vzdálenější pás ne.

## Co je ve složce

| Soubor | Obsah |
|---|---|
| `PLAN.md` | plán zkoušky |
| `kod/prelety.py` | přelety družice nad spáleništi a dosažitelná přesnost |
| `vysledky/prelety.csv` | přelety po požárech, ze kterých se přesnost počítá |

**Kdy vznikl plán:** 24. 12. 2026 16:04, zkouška skončila 16:09. Řádek „Stav“ přibyl po výsledku. Časy jsou z původního soukromého úložiště. Tahle veřejná historie je mladší a sama to nedokazuje.

## Data

| Zdroj | Licence a podmínky |
|---|---|
| [NBAC, obvody požárů 2008–2017](https://cwfis.cfs.nrcan.gc.ca/downloads/nbac/) | Open Government Licence – Canada. Canadian Forest Service. National Burned Area Composite (NBAC). Natural Resources Canada, Canadian Forest Service, Northern Forestry Centre, Edmonton, Alberta. https://cwfis.cfs.nrcan.gc.ca. Z dat je odvozený soubor `vysledky/prelety.csv`, platí pro něj tato licence, ne MITNC. |
| [CALIPSO, katalog drah](https://cmr.earthdata.nasa.gov/search/) | NASA Earthdata, jen veřejný katalog bez účtu |

Staženo: 24. 12. 2026. Data se tu nešíří a licence tohoto úložiště pro ně neplatí.

## Jak výpočet spustit

Příkazy se spouštějí z této složky. Potřeba je [uv](https://docs.astral.sh/uv/).

```sh
mkdir -p data/nbac
uv run kod/prelety.py
```

## Co chybí a co se nedá zopakovat

- Další kroky plánu se nedělaly, program pro ně není.
- NBAC vychází v nových verzích. Adresa v programu míří na verzi z 27. 10. 2026.

## Kdo to připravil a zkontroloval

- **Příprava:** Výpočty, kontroly i text připravily modely AI podle zadání autora.
- **Nezávislý přepočet:** Žádný. Studie skončila před hlavním výpočtem.
- **Oponent:** Připomínka oponenta k ověření družice je zapracovaná v plánu, samostatný posudek ve složce není.
- **Co ověřil člověk:** Zatím nemáme zapsáno, že by něco z této studie ověřil člověk vlastníma rukama.
