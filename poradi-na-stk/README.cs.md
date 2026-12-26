# Záleží na technické kontrole na autě, které šlo na řadu před vámi?

English: [README.md](README.md)

Studie na webu: [vyzkum.kobliha.dev/studie/poradi-na-stk/](https://vyzkum.kobliha.dev/studie/poradi-na-stk/) · zastaveno, uzavřeno 24. 12. 2026

## Výsledek

Stejně jako na webu:

> Nevíme. Neuměli jsme dost spolehlivě ověřit, v jakém pořadí auta šla.

| Potřeba | Vyšlo | Rozdíl |
|---|---|---|
| aspoň 90 % dvojic ve stejném pořadí | 86,5 % | chybělo 3,5 bodu |

Celá otázka stojí na tom, které auto šlo před kterým. Pořadí jsme si proto ověřili podle času emisního měření. Shodnout se mělo aspoň 90 % dvojic, shodlo se 86,5 %.

### Pravidla napsaná předem

Pět nejdůležitějších z osmi. Zbylá tři prošla, dvě z nich těsně nebo s výhradou.

| Pravidlo | Vyšlo | Verdikt |
|---|---|---|
| Čas chybí nejvýš u 5 % záznamů | 1,0 % | prošlo |
| Pořadí podle emisí souhlasí aspoň u 90 % dvojic | 86,5 % | neprošlo |
| Číslo technika je stálé, další rok se vrátí aspoň 80 % | 96–98 % | prošlo |
| Auto z budoucnosti nemá vliv (p aspoň 0,05) | p = 0,021 | neprošlo |
| Vložený účinek 2 body se najde | ve 100 % pokusů | prošlo |

### Co z toho neplyne

- Že na autě před vámi nezáleží, ani že záleží.
- Že technici pracují špatně. Nic takového jsme neměřili a jednotlivé techniky ani stanice nehodnotíme.
- Že auta jsou od roku 2024 v lepším stavu.

### Omezení

- Emise jsou v témže protokolu jen u 5,4 % technických prohlídek, měřítko tedy stojí na malém kusu dat.
- Zkouška s budoucím autem je slabá, její chyba je 0,77 bodu.

## Co je ve složce

| Soubor | Obsah |
|---|---|
| `PLAN.md` | plán zkoušky |
| `kod/vyber_dnu.py`, `kod/nacti.py` | losování dnů a načtení s okamžitým zakrytím VIN, techniků a stanic |
| `kod/zkouska.py`, `kod/spolecne.py` | zkouška |
| `kod/hlavni.py` | hlavní výpočet, běžel jen na umělých datech |
| `vysledky/zkouska.json` | celostátní součty zkoušky |

**Kdy vznikl plán:** 24. 12. 2026 20:04, zkouška skončila týž večer. Časy jsou z původního soukromého úložiště. Tahle veřejná historie je mladší a sama to nedokazuje.

## Data

| Zdroj | Licence a podmínky |
|---|---|
| [Prohlídky vozidel STK a SME](https://istp.data.md.gov.cz/api/lkod) | Ministerstvo dopravy, otevřená data bez omezení užití |

Staženo: 24. 12. 2026. Data se tu nešíří a licence tohoto úložiště pro ně neplatí.

## Jak výpočet spustit

Příkazy se spouštějí z této složky. Potřeba je [uv](https://docs.astral.sh/uv/).

```sh
K='uv run --no-project --with numpy --with pandas --with scipy --with scikit-learn --with pyarrow python'
$K kod/vyber_dnu.py && $K kod/nacti.py && $K kod/zkouska.py
$K kod/hlavni.py --umela
```

## Co chybí a co se nedá zopakovat

- Záznamy prohlídek nešíříme ani zakryté.
- Náhradní čísla techniků a stanic vznikají při každém načtení nově, losované části zkoušky se proto mohou v posledních číslicích lišit.
- Hlavní výsledek nikdo nespočítal.

## Kdo to připravil a zkontroloval

- **Příprava:** Výpočty, kontroly i text připravily modely AI podle zadání autora.
- **Nezávislý přepočet:** Žádný. Studie skončila před hlavním výpočtem.
- **Oponent:** Návrh dostal posudek před zkouškou, ve složce studie ale samostatně uložený není.
- **Co ověřil člověk:** Zatím nemáme zapsáno, že by něco z této studie ověřil člověk vlastníma rukama.
