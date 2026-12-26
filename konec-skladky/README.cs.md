# Zavře se skládka v roce, který provozovatel ohlásil?

English: [README.md](README.md)

Studie na webu: [vyzkum.kobliha.dev/studie/konec-skladky/](https://vyzkum.kobliha.dev/studie/konec-skladky/) · zastaveno, uzavřeno 24. 12. 2026

## Výsledek

Stejně jako na webu:

> Nevíme a ptali jsme se špatně. Kde šlo zjistit, co ohlášený rok znamená, nebyl to slib konce, ale rok, kdy dojde povolené místo.

| Potřeba | Vyšlo | Rozdíl |
|---|---|---|
| význam roku určený aspoň u 14 skládek z 20 | u 9 | chybělo pět skládek |

Nejdřív jsme museli zjistit, co ohlášený rok vůbec znamená. U 20 vylosovaných skládek jsme hledali povolení a zprávy. Aspoň u 14 jsme potřebovali jasnou odpověď, dostali jsme ji u 9.

### Pravidla napsaná předem

Osmé pravidlo hlídalo výpočet intervalu. Napoprvé těsně neprošlo, po opravě programu ano.

| Pravidlo | Vyšlo | Verdikt |
|---|---|---|
| Význam roku určen aspoň u 14 z 20 | 9 z 20 | neprošlo |
| Jeden význam převažuje aspoň v 70 % | 89 % | prošlo |
| Neznámý pozdější stav nejvýš u 10 % | 6,0 % | prošlo |
| Navezené tuny ověřeny aspoň u 25 ze 40 | 11 | neprošlo |
| Otevřeným skládkám chybí tuny nejvýš v 5 % | 6,0 % | neprošlo |
| Zachytitelný rozdíl nejvýš 15 bodů | 16,0 | neprošlo |
| Nezávislý státní záznam o stavu skládky | nedoměřeno | nešlo posoudit |

### Co z toho neplyne

- Že provozovatelé lžou nebo že něco slíbili.
- Že skládky zavírají pozdě. Podíl naplněných termínů jsme nespočítali.
- Nic o malých skládkách, které úřadu nic nehlásí, ani o skládkách v Česku.

### Omezení

- Závěr o významu roku stojí na devíti skládkách. Bez dvou slabších dokladů by jich bylo 7.
- Doklad se s ohlášeným rokem směl rozejít nejvýš o 2 roky. S dvojnásobnou tolerancí by určených nebylo víc než 13, pořád pod čarou.
- Při hledání jsme asi u osmi skládek zahlédli i jejich pozdější stav. Nesečetli jsme ho, ale úplně zakryté to nebylo.

## Co je ve složce

| Soubor | Obsah |
|---|---|
| `PLAN.md` | plán zkoušky |
| `kod/` | stažení, úplnost, falešné testy; hlavní výpočet na skutečných datech neběžel |
| `vysledky/vyznam.csv` | rok hlášený úřadu, rok podle dokladu a určený význam u 20 skládek |
| `vysledky/uplnost.json` | úplnost, falešné testy a zachytitelný rozdíl |
| `vysledky/test_hlavni*.json` | zkouška intervalu před opravou a po ní |

**Kdy vznikl plán:** 24. 12. 2026 22:56, zkouška skončila 23:11. Časy jsou z původního soukromého úložiště. Tahle veřejná historie je mladší a sama to nedokazuje.

## Data

| Zdroj | Licence a podmínky |
|---|---|
| [EPA Envirofacts](https://www.epa.gov/enviro/envirofacts-data-service-api), výkazy skládek 2011–2023 | US EPA, [zpravidla volné dílo](https://edg.epa.gov/data/EPA_Data_License.html) |

Staženo: 24. 12. 2026. Data se tu nešíří a licence tohoto úložiště pro ně neplatí.

## Jak výpočet spustit

Příkazy se spouštějí z této složky. Potřeba je [uv](https://docs.astral.sh/uv/).

```sh
for r in $(seq 2011 2023); do python kod/stahni.py info:$r tuny:$r; done; python kod/stahni.py zarizeni:2011
python kod/uplnost.py
python kod/hlavni.py --test
```

Stačí Python 3.12 bez dalších knihoven.

## Co chybí a co se nedá zopakovat

- **Jména skládek a odkazy na doklady** jsme z `vyznam.csv` vypustili. Pořadí skládek určuje `kod/spolecne.py`, dá se tedy dohledat z dat EPA.
- **Srovnání tun se státními doklady** (11 ze 40) přiložené není, stojí na jednotlivých skládkách.
- Povolení a zprávy států hledal model AI jednotlivě a nešíří se.

## Kdo to připravil a zkontroloval

- **Příprava:** Výpočty, kontroly i text připravily modely AI podle zadání autora.
- **Nezávislý přepočet:** Žádný. Studie skončila před hlavním výpočtem.
- **Oponent:** Posudek návrhu vedl k přísnější kontrole tun, samostatně ve složce studie uložený není.
- **Co ověřil člověk:** Zatím nemáme zapsáno, že by něco z této studie ověřil člověk vlastníma rukama.
