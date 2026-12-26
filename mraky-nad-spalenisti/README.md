# Does a large forest fire change the cloud cover over the burnt land for years?

Česky: [README.cs.md](README.cs.md)

Study on the website: [vyzkum.kobliha.dev/en/studies/clouds-over-burn-scars/](https://vyzkum.kobliha.dev/en/studies/clouds-over-burn-scars/) · stopped, closed 24 December 2026

## Result

As on the website:

> We don’t know. A satellite may be wrong over black ground, and we did not find a precise enough way to check.

| Needed | Result | Gap |
|---|---|---|
| precision of ±1 point or better | ±1.3 points in the best case | error a third larger than allowed |

The satellite’s error had to be pinned down to within ±1 point. Even under the most favourable assumptions we could only get to ±1.3 points, under cautious ones ±4.1. The dot shows the best case: 1 ÷ 1.3.

### Rules written in advance

The plan had five reasons to stop. This was the first to apply; the other steps were not carried out.

| Rule | Result | Verdict |
|---|---|---|
| There is an independent measurement that pins the error down to within ±1 point | ±1.3 | failed |

### What does not follow from this

- That fires do not change cloud cover.
- That satellite measurements of clouds are wrong. We just cannot check them independently in this case.

### Limitations

- The disagreement of 10% between the two satellites is an assumption, not a measurement.
- Our calculation covered the area 30–60 km from the burn scar, not the band further out.

## The plan in brief

This is a summary in English. The binding version is the Czech original, [PLAN.md](PLAN.md). It stays in Czech word for word, because it is the evidence of what was decided in advance.

- **Question.** In the four years after a large fire in Canadian forests, are there more or fewer clouds over the burn scar on summer afternoons than over the surrounding forest?
- **Measure.** Burn scar minus surroundings, years +1 to +4 minus years −5 to −1, without the year of the fire. This was to be calculated only after the pilot.
- **Limits for the pilot.** Stop if there are fewer than 60 fires or 30 independent clusters; if two assessments agree on fewer than 90% of points; if a manual check shows a satellite error whose 95% interval does not include zero; if no independent measurement pins the error down to within ±1 point; or if the noise allows only a change above 1 point to be detected.
- **Rule.** Any one of these is enough to stop. The main conclusion could claim only a change larger than the verified error of the satellite.

## What is in the folder

| File | Contents |
|---|---|
| `PLAN.md` | plan of the pilot |
| `kod/prelety.py` | satellite passes over burn scars and the achievable precision |
| `vysledky/prelety.csv` | passes by fire, from which the precision is calculated |

**When the plan was written:** 24 December 2026 16:04, the pilot ended 16:09. The line “Stav” (status) was added after the result. The times come from the original private repository. This public history is younger and does not prove them on its own.

### Czech names

Programs and result files keep their Czech names. The main ones:

`prelety` satellite passes.

Columns in `vysledky/prelety.csv`: `pozar` fire, `zona` zone (`okoli` surroundings, otherwise the burn scar), `obdobi` period (`pred` before, `po` after), `drah` track (file name), `km` length in km.

## Data

| Source | Licence and terms |
|---|---|
| [NBAC, fire perimeters 2008–2017](https://cwfis.cfs.nrcan.gc.ca/downloads/nbac/) | Open Government Licence – Canada. Canadian Forest Service. National Burned Area Composite (NBAC). Natural Resources Canada, Canadian Forest Service, Northern Forestry Centre, Edmonton, Alberta. https://cwfis.cfs.nrcan.gc.ca. The file `vysledky/prelety.csv` is derived from the data and is covered by this licence, not by MITNC. |
| [CALIPSO, catalogue of tracks](https://cmr.earthdata.nasa.gov/search/) | NASA Earthdata, public catalogue only, no account |

Downloaded: 24 December 2026. The data are not distributed here and the licence of this repository does not apply to them.

## How to run the calculation

Run the commands from this folder. You need [uv](https://docs.astral.sh/uv/).

```sh
mkdir -p data/nbac
uv run kod/prelety.py
```

## What is missing and what cannot be repeated

- The further steps of the plan were not carried out; there is no program for them.
- NBAC comes out in new versions. The address in the program points to the version of 27 October 2026.

## Who prepared and checked it

- **Preparation:** AI models prepared the calculations, the checks and the text to the author’s brief.
- **Independent recalculation:** None. The study ended before the main calculation.
- **Critic:** The critic’s comment on checking the satellite is included in the plan; there is no separate assessment in the folder.
- **What a human verified:** So far we have no record of a human having personally verified anything in this study.
