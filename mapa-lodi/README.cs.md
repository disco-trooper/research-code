# Kolik moře vezme větrníkům vadná mapa lodí?

English: [README.md](README.md)

Studie na webu: [vyzkum.kobliha.dev/studie/mapa-lodi/](https://vyzkum.kobliha.dev/studie/mapa-lodi/) · dopočítáno, uzavřeno 25. 12. 2026

## Výsledek

Stejně jako na webu:

> Evropský energetický model PyPSA-Eur kvůli ní předem škrtne asi 40 % moře, které by jinak pro větrníky připadalo v úvahu. Skutečný provoz by při stejném prahu neškrtl skoro nic. Výsledek modelu se ale opravou při zhruba dnešní spotřebě elektřiny skoro nezmění. Při dvojnásobné vyšlo v nejlevnějším řešení víc větru na moři, předpověď to ale není.

| Potřeba | Vyšlo | Rozdíl |
|---|---|---|
| stejný závěr pro země s aspoň 75 % moře | země s 72,6 % moře | chybělo 2,4 bodu |

Že je mapa vadná, je jisté i bez čáry. Čára patří k jiné otázce: jestli jde o všech 25 zemích říct jednu větu. Předem jsme chtěli stejný závěr pro země s aspoň 75 % moře. Vyšlo 72,6 %, a tak píšeme „země se liší“.

### Co z toho neplyne

- Že je vyřazené moře volné pro větrníky. Lodím se vyhnout musí, jen podle správné mapy.
- Že chyba mění účty za elektřinu. Modelová cena není cena pro domácnost, chybí v ní daně, distribuce i obchodníci.
- Že na mapě nezáleží. Vyzkoušeli jsme jen samotnou elektřinu, se zhruba dnešní a s dvojnásobnou spotřebou. S teplem, dopravou a výrobou vodíku může být vliv větší i menší.
- Že je mapa v pořádku. Opravit se má tak jako tak.
- Že jsou špatně studie, které model používají. Mohly mít jiné nastavení nebo jinou spotřebu.
- Nic o zemích mimo tabulku. Chybí třeba Turecko, Ukrajina a Island.

### Omezení

- Jak čísla v mapě vznikla, nevíme jistě. Počítadlo je vysvětlení, které na ně sedí.
- Evropská mapa EMODnet taky není pravda sama. Nula v ní může znamenat špatný příjem signálu, ve Finsku jich je 7,8 %.
- Model počítá po menších oblastech. Vyřazená plocha se tím změní nejvýš o 0,7 % moře, ve Slovinsku o 1,0 %.
- Pokus s modelem má jeden rok počasí, 2013, a celou Evropu shrnuje do 50 bodů sítě. O konkrétním moři nic neříká.
- Práh 3 hodiny pro rušné moře pochází z cizí studie. Podle ní šlo o hodiny za rok, ne za měsíc. Proto uvádíme i ostatní prahy.

## Co je ve složce

| Soubor | Obsah |
|---|---|
| `PLAN.md`, `PLAN-EVROPA.md` | předem zapsané plány se všemi změnami |
| `evropa.py`, `zkouska.py`, `cesta_a.py`, `cesta_b.py`, `tvary.py`, `zaver.py`, `pricina.py` | výpočet vyřazeného moře dvěma cestami, závěry podle předem daných pravidel |
| `test_*.py` | 56 zkoušek na umělých mapách |
| `vysledky/evropa.csv`, `vysledek_evropa.json`, `vysledek.json` | výsledky pro 25 zemí a podrobně pro Dánsko a Řecko |
| `kontrola_vstupu.json`, `kontrola_evropa.json` | otisky vstupů a technické kontroly |
| `prepocet/` | nezávislý přepočet Dánska a Řecka, rozbor Norska a čísla bodového přepočtu všech zemí |
| `oponent-vysledku/` | čtyři předem zapsané testy oponenta, program a výpis |
| `kontrola.py`, `ukazka/` | krátké kontroly, na kterých je vada mapy vidět |

**Kdy vznikl plán:** `PLAN.md` (Dánsko a Řecko): 25. 12. 2026 18:08, změny po posudku 18:41, výpočet dopadu 18:49. `PLAN-EVROPA.md` (25 zemí): 25. 12. 2026 19:36, změny 19:58 a 20:14, výpočet 20:53. Časy jsou z původního soukromého úložiště. Tahle veřejná historie je mladší a sama to nedokazuje.

**Převzatý kód.** Funkce `zjednodus`, `more_zemi` a `breh_zemi` v `tvary.py` jsou zkrácené z modelu [PyPSA-Eur](https://github.com/PyPSA/pypsa-eur) (© The PyPSA-Eur Authors) a zůstávají pod jeho licencí MIT, text je v [`LICENSES/PyPSA-Eur-MIT.txt`](LICENSES/PyPSA-Eur-MIT.txt).

## Data

| Zdroj | Licence a podmínky |
|---|---|
| [Global Shipping Traffic Density](https://datacatalog.worldbank.org/search/dataset/0037580/global-shipping-traffic-density), souhrnná vrstva z [Zenodo 16894236](https://zenodo.org/records/16894236) | Světová banka a MMF, CC BY 4.0 |
| tamtéž, ropná vrstva *Ship Density - Oil and Gas* | Světová banka a MMF, CC BY 4.0; stahuje se ručně |
| [EMODnet Human Activities](https://emodnet.ec.europa.eu/en/human-activities), roční hustota lodí 2017–2020 | CC BY 4.0 |
| Marine Regions v12, hranice moří ([archiv PyPSA](https://data.pypsa.org/workflows/eur)) | CC BY 4.0 |
| Natura 2000 (tamtéž) | EEA, CC BY 4.0 |
| GEBCO 2014, hloubky (tamtéž) | volné dílo |
| Kraje NUTS 2021 (tamtéž) | © EuroGeographics, jen nekomerční užití |

Staženo: 25. 12. 2026. Data se tu nešíří a licence tohoto úložiště pro ně neplatí. Neplatí ani pro číselné výsledky v této složce (`vysledek*.json`, `kontrola_evropa.json`, `vysledky/`, `prepocet/**/*.md`, `oponent-vysledku/vypis-testu.txt`): jsou spočítané i z hranic © EuroGeographics a smějí se užít jen nekomerčně.

## Jak výpočet spustit

Příkazy se spouštějí z této složky. Potřeba je [uv](https://docs.astral.sh/uv/).

```sh
# ropnou vrstvu nejdřív stáhněte ručně do data/ShipDensity_OilGas.zip
./stahni.sh                                   # asi 1,3 GB
uv run pytest -q                              # umělé mapy, asi minuta, data nepotřebuje
uv run python zkouska.py dopad --povolit-dopad
uv run python evropa.py kontrola
uv run python evropa.py dopad --povolit-dopad # desítky minut, do 12 GB paměti
```

Rychlá ukázka vady jen pro Dánsko je v [`ukazka/`](ukazka/README.md).

## Co chybí a co se nedá zopakovat

- **Pokus s modelem evropské elektřiny.** Čísla z oddílů „Změnila by oprava výsledek?“ (57,2 a 58,2 GW, 0,02 % nákladů a další) a „A při dvojnásobné spotřebě?“ (122,6 a 144,4 GW, −0,11 % nákladů a další) z těchto programů nevzešla. Výpočet je hotový, jeho program tu ale není.
- **Program bodového přepočtu 25 zemí** se neuložil. Jsou tu jen jeho čísla (`prepocet/bodovy/`), první běh měl chybu na severním okraji a druhý ji opravuje.
- Soubory s daty se nešíří. Otisky použitých souborů jsou v `kontrola_vstupu.json`; s jiným souborem se výpočet zastaví.

## Kdo to připravil a zkontroloval

- **Příprava:** Výpočty, kontroly i text připravily modely AI podle zadání autora.
- **Nezávislý přepočet:** Čísla sedí, formálně ale přepočet neprošel celý. Dánsko a Řecko spočítal jiný program od začátku do konce, rozdíl je nejvýš 0,013 %. Všech 25 zemí prošel hrubší výpočet z bodů a podíl vyřazeného moře se v žádné neliší o víc než 0,49 bodu. Pravidlo ale chtělo i shodu plochy moře do 1 % v každé zemi. Bulharsko a Bosna ho o kousek nesplnily, a tak verdikt zní „nesouhlasí“. Výsledky pokusu s modelem elektřiny přepočítala z uložených výstupů jiná instance AI a čísla jí vyšla stejně. Samotné běhy modelu nikdo neopakoval.
- **Oponent:** Verdikt: obstojí po úpravě textu. Úpravy jsou zapracované. Výsledek pokusu s modelem elektřiny dostal stejný verdikt. Doplňkové běhy posoudila tatáž instance AI, která je navrhla, jejich volbu tedy nikdo nezávislý neposoudil.
- **Co ověřil člověk:** Zatím nemáme zapsáno, že by něco z této studie ověřil člověk vlastníma rukama.
