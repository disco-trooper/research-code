# How much sea does a faulty shipping map take away from wind turbines?

Česky: [README.cs.md](README.cs.md)

Study on the website: [vyzkum.kobliha.dev/en/studies/ship-map/](https://vyzkum.kobliha.dev/en/studies/ship-map/) · completed, closed 25 December 2026

## Result

As on the website:

> Because of the faulty map, the European energy model PyPSA-Eur rules out in advance about 40% of the sea that would otherwise be considered for wind turbines. At the same threshold, real traffic would rule out almost nothing. At roughly today’s electricity consumption, though, correcting the map hardly changes the model’s result. With double the consumption, the cheapest solution had more offshore wind, but that is not a forecast.

| Needed | Result | Gap |
|---|---|---|
| the same conclusion for countries with at least 75% of the sea | countries with 72.6% of the sea | short by 2.4 points |

That the map is faulty is certain even without the line. The line belongs to a different question: whether one sentence can be said about all 25 countries. We decided in advance that we wanted the same conclusion for countries with at least 75% of the sea. The result was 72.6%, so we write “countries differ”.

### What does not follow from this

- That the excluded sea is free for wind turbines. They do have to keep clear of ships, but on the basis of a correct map.
- That the error changes electricity bills. The modelled price is not a household price; it leaves out taxes, distribution and suppliers.
- That the map does not matter. We tested only electricity on its own, with roughly today’s consumption and with double the consumption. With heating, transport and hydrogen production, the effect may be larger or smaller.
- That the map is fine. It should be corrected either way.
- That the studies using the model are wrong. They may have had different settings or different consumption.
- Anything about countries outside the table. Turkey, Ukraine and Iceland, for example, are missing.

### Limitations

- We do not know for certain how the numbers in the map came about. A counter is an explanation that fits them.
- The European EMODnet map is not the truth itself either. A zero in it can mean poor signal reception; in Finland zeros make up 7.8%.
- The model calculates in smaller regions. That changes the excluded area by at most 0.7% of the sea, and by 1.0% in Slovenia.
- The experiment with the model uses one year of weather, 2013, and condenses all of Europe into 50 grid nodes. It says nothing about any particular sea.
- The threshold of 3 hours for busy sea comes from someone else’s study. According to that study it was hours per year, not per month. That is why we also give the other thresholds.

## The plan in brief

This is a summary in English. The binding version is the Czech original, [PLAN.md](PLAN.md) and [PLAN-EVROPA.md](PLAN-EVROPA.md). They stay in Czech word for word, because they are the evidence of what was decided in advance.

- **Question.** How much sea does PyPSA-Eur’s shipping layer exclude, and does it pick out the busy sea? First for Denmark and Greece, then for all 25 countries in the model that have a sea.
- **Measure.** L is the share of the sea otherwise allowed by the model that the shipping layer removes. H − F is the share of busy sea excluded minus the share of quiet sea excluded; busy means at least 3 ship hours per km² per month according to EMODnet. The “contribution of the numbers” is H − F minus the same figure from a control in which every non-zero square counts equally.
- **Conclusion for each country.** L below 3%: “the faulty map hardly changes the possible area here”. Otherwise H − F below 0.2: “the model does not exclude busy sea much more often than quiet sea”. H − F at least 0.2 and contribution below 0.1: “the places fit a little, but only because there were ships there at all”. Both at or above the limit: “the exclusion partly follows traffic”. If another threshold (0.25, 1 or 10), a single year or the second method gives a different row, the conclusion becomes “it depends on the method of calculation”. No verdict below 500 km² of assessed sea.
- **Conclusion for all countries.** One sentence is allowed only if countries holding at least 75% of the assessed sea share the same main verdict as the average. Otherwise: “Countries differ, there is no common conclusion.”
- **Stopping.** Two independent methods may differ by at most 1% of the sea in every country; otherwise no summary is produced.
- **Not blind.** When the plan for 25 countries was written, the results for Denmark and Greece were already known. The plan says so and asks for the total without them as well.
- **Changes.** Both plans were changed after the critic’s assessment and before the impact was calculated. Replaced sections are kept and marked.

## What is in the folder

| File | Contents |
|---|---|
| `PLAN.md`, `PLAN-EVROPA.md` | plans written in advance, with all changes |
| `evropa.py`, `zkouska.py`, `cesta_a.py`, `cesta_b.py`, `tvary.py`, `zaver.py`, `pricina.py` | calculation of the excluded sea in two ways, conclusions according to rules set in advance |
| `test_*.py` | 56 tests on artificial maps |
| `vysledky/evropa.csv`, `vysledek_evropa.json`, `vysledek.json` | results for 25 countries, and in detail for Denmark and Greece |
| `kontrola_vstupu.json`, `kontrola_evropa.json` | fingerprints of the inputs and technical checks |
| `prepocet/` | independent recalculation of Denmark and Greece, analysis of Norway, and numbers from the point-based recalculation of all countries |
| `oponent-vysledku/` | four tests by the critic, written in advance, with the program and its output |
| `kontrola.py`, `ukazka/` | short checks that make the fault in the map visible |

**When the plan was written:** `PLAN.md` (Denmark and Greece): 25 December 2026 18:08, changes after the assessment 18:41, calculation of the impact 18:49. `PLAN-EVROPA.md` (25 countries): 25 December 2026 19:36, changes 19:58 and 20:14, calculation 20:53. The times come from the original private repository. This public history is younger and does not prove them on its own.

**Third-party code.** The functions `zjednodus`, `more_zemi` and `breh_zemi` in `tvary.py` are shortened from the model [PyPSA-Eur](https://github.com/PyPSA/pypsa-eur) (© The PyPSA-Eur Authors) and remain under its MIT licence; the text is in [`LICENSES/PyPSA-Eur-MIT.txt`](LICENSES/PyPSA-Eur-MIT.txt).

### Czech names

Programs and result files keep their Czech names. The main ones:

`zkouska` pilot, `cesta_a` and `cesta_b` method A and method B, `tvary` shapes, `zaver` conclusion, `pricina` cause, `kontrola` check, `prepocet` recalculation, `oponent-vysledku` critic of the result, `ukazka` demonstration, `stahni` download.

Columns in `vysledky/evropa.csv`: `zeme` country, `posuzovane_more_km2` assessed sea, `vyrazeno_km2` and `vyrazeno_proc` excluded sea in km² and per cent, `klidne_vyrazene_km2` excluded quiet sea, `rusne_propustene_km2` busy sea let through, `H`, `F`, `H_minus_F` as in the plan, `prinos` contribution of the numbers, `zaver` conclusion, `hlavni_verdikt` main verdict, `pevny` holds under other settings, `prah` threshold, `emodnet_nuly_proc` zeros in EMODnet in per cent.

## Data

| Source | Licence and terms |
|---|---|
| [Global Shipping Traffic Density](https://datacatalog.worldbank.org/search/dataset/0037580/global-shipping-traffic-density), combined layer from [Zenodo 16894236](https://zenodo.org/records/16894236) | World Bank and IMF, CC BY 4.0 |
| same source, oil and gas layer *Ship Density - Oil and Gas* | World Bank and IMF, CC BY 4.0; downloaded by hand |
| [EMODnet Human Activities](https://emodnet.ec.europa.eu/en/human-activities), annual vessel density 2017–2020 | CC BY 4.0 |
| Marine Regions v12, maritime boundaries ([PyPSA archive](https://data.pypsa.org/workflows/eur)) | CC BY 4.0 |
| Natura 2000 (same source) | EEA, CC BY 4.0 |
| GEBCO 2014, depths (same source) | public domain |
| NUTS 2021 regions (same source) | © EuroGeographics, non-commercial use only |

Downloaded: 25 December 2026. The data are not distributed here and the licence of this repository does not apply to them. Nor does it apply to the numerical results in this folder (`vysledek*.json`, `kontrola_evropa.json`, `vysledky/`, `prepocet/**/*.md`, `oponent-vysledku/vypis-testu.txt`): they are calculated partly from boundaries © EuroGeographics and may be used only non-commercially.

## How to run the calculation

Run the commands from this folder. You need [uv](https://docs.astral.sh/uv/).

```sh
# first download the oil and gas layer by hand to data/ShipDensity_OilGas.zip
./stahni.sh                                   # about 1.3 GB
uv run pytest -q                              # artificial maps, about a minute, needs no data
uv run python zkouska.py dopad --povolit-dopad
uv run python evropa.py kontrola
uv run python evropa.py dopad --povolit-dopad # tens of minutes, up to 12 GB of memory
```

A quick demonstration of the fault, for Denmark only, is in [`ukazka/`](ukazka/README.md).

## What is missing and what cannot be repeated

- **The experiment with the model of European electricity.** The numbers in the sections “Would the correction change the result?” (57.2 and 58.2 GW, 0.02% of costs and others) and “And with double the consumption?” (122.6 and 144.4 GW, −0.11% of costs and others) did not come from these programs. The calculation is finished, but its program is not here.
- **The program for the point-based recalculation of 25 countries** was not saved. Only its numbers are here (`prepocet/bodovy/`); the first run had an error on the northern edge and the second one corrects it.
- The data files are not distributed. Fingerprints of the files used are in `kontrola_vstupu.json`; with a different file the calculation stops.

## Who prepared and checked it

- **Preparation:** AI models prepared the calculations, the checks and the text to the author’s brief.
- **Independent recalculation:** The numbers agree, but formally the recalculation did not pass in full. Denmark and Greece were calculated from start to finish by a different program, and the difference is at most 0.013%. All 25 countries went through a coarser calculation from points, and the share of excluded sea does not differ by more than 0.49 points in any of them. But the rule also required the sea area to agree to within 1% in every country. Bulgaria and Bosnia narrowly missed that, so the verdict is “does not agree”. The results of the experiment with the electricity model were recalculated from the saved outputs by a different AI instance, which got the same numbers. Nobody has repeated the model runs themselves.
- **Critic:** Verdict: stands after changes to the text. The changes have been made. The result of the experiment with the electricity model received the same verdict. The extra runs were assessed by the same AI instance that proposed them, so nobody independent has assessed the choice of runs.
- **What a human verified:** So far we have no record of a human having personally verified anything in this study.
