# Uměl první předpovídač počasí víc než říct „zítra jako dnes“?

English: [README.md](README.md)

Studie na webu: [vyzkum.kobliha.dev/studie/prvni-predpovedi-pocasi/](https://vyzkum.kobliha.dev/studie/prvni-predpovedi-pocasi/) · zastaveno, uzavřeno 25. 12. 2026

## Výsledek

Stejně jako na webu:

> Nevíme. Staré listy se přečíst dají, ale výpočet neprošel vlastní kontrolou, a tak jsme ho na skutečná data nepustili.

| Potřeba | Vyšlo | Rozdíl |
|---|---|---|
| odchylka nejvýš ±1 bod | 1,4 bodu v nejhorším případě | nepřesné o dvě pětiny víc, než smělo být |

Vymyslíme si předpovídače, který zná jen obvyklý vítr. Ten nemá porazit nikoho, jeho náskok má být nula, nejvýš ±1 bod. Ve třech umělých počasích měl 1,2, 1,4 a 0,8. Tečka ukazuje ten nejhorší případ.

### Pravidla napsaná předem

Nejdůležitější z nich. První tři se měřily na starých listech, ostatní na umělém počasí.

| Pravidlo | Vyšlo | Verdikt |
|---|---|---|
| Dva přepisy předpovědi se shodnou aspoň v 90 % | 91,1 % | prošlo |
| Dva přepisy ranního větru se shodnou aspoň v 90 % | 100 % | prošlo |
| Směr je použitelný aspoň v 70 % předpovědí | 89 % | prošlo |
| Zachytitelný rozdíl nejvýš 6 bodů | nejvýš 5,8 | prošlo |
| Interval obsahuje pravdu v 92–98 % pokusů | 94–97 % | prošlo |
| Kdo zná jen obvyklý vítr, vyjde do ±1 bod | až 1,4 | neprošlo |

### Co z toho neplyne

- Že FitzRoy předpovídal špatně, ani že dobře. Úspěšnost nikdo nespočítal.
- Nic o jeho výstrahách před bouřkami. Ty jsme nezkoumali.
- Že otázka nemá odpověď. S jinou kontrolou by šlo začít znovu, ale s novým plánem.

### Omezení

- Předpověď platila na celý den, měření je z osmi ráno. I dobrý předpovídač by na tom část bodů ztratil.
- Na některých listech jsou barevné opravy. Zda vznikly před vydáním, nebo až odpoledne, nevíme.
- Listy četly jen programy, člověk zatím žádný.

## Co je ve složce

| Soubor | Obsah |
|---|---|
| `PLAN.md`, `zkouska-2/PLAN.md`, `zkouska-1/PLAN.md` | třetí, druhý a první plán |
| `PRAVIDLA-TEXTU.md` | jak se text předpovědi převede na čísla |
| `kod/` | programy druhé zkoušky a zkoušek na umělém počasí; hlavní test na skutečných datech neběžel |
| `zkouska-1/` | programy, pravidla a výsledky první zkoušky (43 %) |
| `vysledky/zkouska2.json` | shoda přepisů ve druhé zkoušce (91,1 %) |
| `vysledky/umela-3-po-oprave.json` | podmínka, která neprošla (1,2, 1,4 a 0,8 bodu) |
| `losovani.csv` | vylosované dny pro ostrý běh |

**Kdy vznikl plán:** první plán 24. 12. 2026 22:58 (`zkouska-1/PLAN.md`), druhý 25. 12. 2:33 (`zkouska-2/PLAN.md`), třetí 3:58 a doplněk 4:09 (`PLAN.md`), konec 4:18. Časy jsou z původního soukromého úložiště. Tahle veřejná historie je mladší a sama to nedokazuje.

## Data

| Zdroj | Licence a podmínky |
|---|---|
| [Denní zprávy o počasí](https://digital.nmla.metoffice.gov.uk/SO_8b73c30c-dd68-462a-8046-596fb60ef9be/) | Met Office, Open Government Licence |
| [Tlak vzduchu ze stejných let](https://zenodo.org/records/11001125) | Zenodo, CC BY 4.0 |

Staženo: 24. a 25. 12. 2026. Data se tu nešíří a licence tohoto úložiště pro ně neplatí.

## Jak výpočet spustit

Příkazy se spouštějí z této složky. Potřeba je [uv](https://docs.astral.sh/uv/).

```sh
uv run --no-project --with numpy --with pillow python kod/umela.py   # umělé počasí, data nepotřebuje
```

Listy se stahují ručně v prohlížeči po měsících do `data/`. Přepisy volaly jazykové modely přes nástroje `omp` a `agy`.

## Co chybí a co se nedá zopakovat

- **Přepisy listů** se neuložily do historie verzí a přiložené nejsou, zůstaly jen součty. Nový přepis stejnými modely nemusí vyjít stejně.
- Úspěšnost FitzRoyových předpovědí nikdo nespočítal.

## Kdo to připravil a zkontroloval

- **Příprava:** Výpočty, kontroly i text připravily modely AI podle zadání autora.
- **Nezávislý přepočet:** Žádný. Studie skončila před hlavním výpočtem.
- **Oponent:** Verdikt: spustit po opravách. Opravy jsou hotové, jedna z nových podmínek ale neprošla.
- **Co ověřil člověk:** Zatím nemáme zapsáno, že by něco z této studie ověřil člověk vlastníma rukama.
