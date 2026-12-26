# Did the weather follow Stalin’s six-day week?

Česky: [README.cs.md](README.cs.md)

Study on the website: [vyzkum.kobliha.dev/en/studies/stalins-calendar/](https://vyzkum.kobliha.dev/en/studies/stalins-calendar/) · completed, closed 24 December 2026

## Result

As on the website:

> We found nothing. On the shared days off, temperatures in large Soviet cities were not demonstrably different from other days.

| Needed | Result | Gap |
|---|---|---|
| a difference of at least 0.068 °C | 0.037 °C | short by 0.031 °C |

We decided in advance to count as a finding only a difference that a randomly shifted calendar would produce in at most 5% of cases. That came to 0.068 °C. We measured 0.037 °C, a difference that chance can produce too. The difference is negative; the line shows only its size.

### Rules written in advance

Four conditions under which the calculation was allowed at all. During the pilot, the real days off were erased as soon as the data were loaded, so that nobody would see the result in advance.

| Rule | Result | Verdict |
|---|---|---|
| At least 20 industrial and 10 remote stations | 28 and 100 | passed |
| Error of the industrial group at most 0.05 °C | 0.0345 °C | passed |
| An artificially inserted 0.1 °C is found again by the calculation | 0.1002 °C | passed |
| Days in the archive are not shifted | a shift of zero wherever there were enough data | passed |

### What does not follow from this

- That the day off had no effect on the weather whatsoever. The test does not rule out a small or diluted effect.
- That factories stood still on days off. On 1 July 1935, 25.8% of industrial workers were working in continuous operation.
- Anything about the dispute over whether today’s weekends change the weather.

### Limitations

- Only 7 of the 28 city stations lie near a site of heavy industry. This is about large cities rather than steelworks.
- We checked the shift of days against hourly reports for 19 of the 28 city stations.
- The calculation did not take into account two days off that had been moved (30 December 1935 and 24 June 1938). That is two out of more than 500 days.

## The plan in brief

This is a summary in English. The binding version is the Czech original, [PLAN.md](PLAN.md). It stays in Czech word for word, because it is the evidence of what was decided in advance.

- **Question.** Did the difference between daytime and night-time temperature in large and industrial cities of the USSR differ on the shared days off (6th, 12th, 18th, 24th and 30th) from other days?
- **Measure.** H is the average contrast of 28 city stations minus the average contrast of 100 remote stations. A contrast is the average of TMAX − TMIN on days off minus the average on other days. Chance is represented by 5,000 calendars with randomly shifted days off.
- **Conclusion.** p(H) ≤ 0.05: a city difference, with an independent recalculation required before publication. p(H) > 0.05 but p ≤ 0.05 for the cities alone: undetermined, not presented as a finding. Otherwise: “we found nothing”, with the interval for H.
- **Safeguards.** One run, with code and data locked by fingerprint. Secondary calculations do not change the main conclusion.

## What is in the folder

| File | Contents |
|---|---|
| `PLAN.md` | the final plan |
| `kod/00` to `kod/04` | download, selection of stations, check of days, pilot with the result hidden |
| `kod/05_hlavni.py` | main calculation |
| `kod/oponent/` | the critic’s own program for the pilot and its output |
| `data/seznam_stanic.csv` | frozen list of stations, whose fingerprint the plan refers to |
| `vysledky/` | result, pilot, check of days and fingerprints |

**When the plan was written:** 24 December 2026 16:04; third and final version 16:26, calculation 16:30. The line “Stav” (status) was added after the result. The times come from the original private repository. This public history is younger and does not prove them on its own.

### Czech names

Programs and result files keep their Czech names. The main ones:

`pokryti` coverage, `seznam` list, `dny` days, `zkouska` pilot, `hlavni` main, `zamek` lock, `prepocet` recalculation, `rozdil_mesta_odlehle` difference between cities and remote stations.

Columns in `data/seznam_stanic.csv`: `jmeno` name, `podil_dnu` share of days, `skupina` group (`prumyslova` city and industrial, `odlehla` remote, `mimo_SSSR` outside the USSR), `tezky_prumysl_A` heavy industry, `nejblizsi_mesto` nearest city. In `vysledky/hlavni.json`: `H_mesta_minus_odlehle` main number, `rozdil` difference, `volno` days off, `nedele` Sunday.

## Data

| Source | Licence and terms |
|---|---|
| [GHCN-Daily](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily) | NOAA. CC0 according to the [data.gov catalogue](https://catalog.data.gov/dataset/global-historical-climatology-network-daily-ghcn-daily-version-3); the NCEI record asks for this citation: Menne, M. J. et al. (2012): Global Historical Climatology Network – Daily, Version 3. https://doi.org/10.7289/V5D21VHZ |
| [ISD, hourly reports](https://www.ncei.noaa.gov/products/land-based-station/integrated-surface-database) | NOAA; check the terms at the source |
| [GeoNames cities500](https://download.geonames.org/export/dump/), locations of cities | CC BY 4.0 |

Downloaded: 24 December 2026. The data are not distributed here, except for the list of stations (NOAA; GeoNames, CC BY 4.0, modified), and the licence of this repository does not apply to them.

## How to run the calculation

Run the commands from this folder. You need [uv](https://docs.astral.sh/uv/).

```sh
sh kod/spust.sh          # download and pilot; for GeoNames see the note in the file
rm vysledky/hlavni.json  # otherwise the program refuses to run a second time
uv run --project kod kod/05_hlavni.py --ostry
```

With the same data the calculation gives the same file. NOAA keeps correcting its data, so after a new download the program reports changed files and asks for a new lock (`--zamek`).

## What is missing and what cannot be repeated

- The period sources for the selection of cities are not included; the citation is in `kod/02_seznam.py`.
- The final result itself was not recalculated by a second program; the critic recalculated the pilot.

## Who prepared and checked it

- **Preparation:** AI models prepared the calculations, the checks and the text to the author’s brief.
- **Independent recalculation:** Before the run, the critic recalculated the pilot with its own program: the error, the inserted difference and the false alarms. The final result itself has not been recalculated by a second program; the plan required that only for a finding.
- **Critic:** Verdict before the run: run after changes. All six changes are in the plan.
- **What a human verified:** So far we have no record of a human having verified anything in this study with their own hands.
