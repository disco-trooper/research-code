# Měří dotazník PISA zčásti jen náladu po právě dopsaném testu?

English: [README.md](README.md)

Studie na webu: [vyzkum.kobliha.dev/studie/dotaznik-pisa/](https://vyzkum.kobliha.dev/studie/dotaznik-pisa/) · zastaveno, uzavřeno 24. 12. 2026

## Výsledek

Stejně jako na webu:

> Nevíme. Část žáků dostala losem těžší úlohy, jenže jim test skoro o nic těžší nepřipadal.

| Potřeba | Vyšlo | Rozdíl |
|---|---|---|
| aspoň 0,05 směrodatné odchylky | 0,038 | chyběla čtvrtina |

Ptali jsme se: připadal test těžší těm, kdo dostali těžší úlohy? Aby mělo smysl hledat stopu v dalších odpovědích, musel by se pocit obtížnosti lišit aspoň o 0,05 směrodatné odchylky. Lišil se o 0,038, s chybou 0,003.

### Pravidla napsaná předem

| Pravidlo | Vyšlo | Verdikt |
|---|---|---|
| Podíly losu sedí do 2 bodů | nejvýš 0,31 bodu | prošlo |
| Původ žáků v obou větvích stejný do 0,05 SD | nejvýš 0,006 | prošlo |
| Rozdíl úspěšnosti aspoň 8 bodů | 9,07 | prošlo |
| Pocit obtížnosti se liší aspoň o 0,05 SD | 0,038 | neprošlo |
| Chybějící dotazníky se liší nejvýš o 1 bod | 0,18 | prošlo |
| Chyba odhadu nejvýš 0,010 SD | 0,0035 | prošlo |

### Co z toho neplyne

- Že dotazník PISA je v pořádku. Hlavní výsledek jsme nespočítali ani neviděli.
- Že je zkreslený. Ani to jsme nezjistili.
- Nic o tom, jak čtou čeští žáci.

### Omezení

- U 16 403 žáků chybí údaj o výkonu v úvodu, takže je nešlo zařadit. Většina je z Emirátů.
- Ukazatel jsme vážili stejně pro každého žáka. S vahami OECD vyjde rozdíl ještě menší, 0,026.

## Co je ve složce

| Soubor | Obsah |
|---|---|
| `PLAN.md` | plán zkoušky |
| `kod/` | stažení, načtení se zakrytím odpovědí, zkouška |
| `vysledky/zkouska.json` | všechna čísla zkoušky |
| `vysledky/sha256.txt` | otisky stažených souborů |

**Kdy vznikl plán:** 24. 12. 2026 16:56, zkouška skončila 17:16. Řádek „Stav“ přibyl po výsledku. Časy jsou z původního soukromého úložiště. Tahle veřejná historie je mladší a sama to nedokazuje.

## Data

| Zdroj | Licence a podmínky |
|---|---|
| [PISA 2018](https://www.oecd.org/en/data/datasets/pisa-2018-database.html), žákovský dotazník a kognitivní soubor | OECD, [podmínky užití](https://www.oecd.org/en/about/terms-conditions.html), nutná citace |

Staženo: 24. 12. 2026. Data se tu nešíří a licence tohoto úložiště pro ně neplatí.

## Jak výpočet spustit

Příkazy se spouštějí z této složky. Potřeba je [uv](https://docs.astral.sh/uv/).

```sh
sh kod/spust.sh
```

## Co chybí a co se nedá zopakovat

- Program pro hlavní výsledek neexistuje. Studie skončila před ním.
- Data OECD se tu nešíří, stáhnou se bez registrace.

## Kdo to připravil a zkontroloval

- **Příprava:** Výpočty, kontroly i text připravily modely AI podle zadání autora.
- **Nezávislý přepočet:** Žádný. Studie skončila před hlavním výpočtem.
- **Oponent:** Ve složce studie není samostatný posudek uložený.
- **Co ověřil člověk:** Zatím nemáme zapsáno, že by něco z této studie ověřil člověk vlastníma rukama.
