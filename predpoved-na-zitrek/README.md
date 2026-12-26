# Did rain forecasts improve before computers arrived?

Česky: [README.cs.md](README.cs.md)

Study on the website: [vyzkum.kobliha.dev/en/studies/forecast-for-tomorrow/](https://vyzkum.kobliha.dev/en/studies/forecast-for-tomorrow/) · completed, closed 26 December 2026

## Result

As on the website:

> We don’t know. Not even 84 thousand forecasts settled it.

| Needed | Result | Gap |
|---|---|---|
| at least 3 points, range above zero | +1.2 points, possibly −0.7 to +3.0 | inconclusive |

We decided in advance that an improvement meant at least 3 points, with the whole range above zero. The result was +1.2 points with a range of −0.7 to +3.0. The points say by how many per cent the bureau’s error was smaller than that of a simple rule.

### What does not follow from this

- That forecasts did not improve.
- Anything about temperature, wind or warnings.
- Anything about other bureaux or the whole of the US.

### Limitations

- **No human verified the readings, although the plan required it.** Only after the result did we entrust a check of 100 entries to two language models from different companies. The first had 3 errors, the second 2; at most 3 were allowed. An entry that the model could not decide also counts as an error.
- A mistake that all the models made in the same way would not be revealed by this.

## The plan in brief

This is a summary in English. The binding version is the Czech original, [PLAN-2.md](PLAN-2.md) and [PLAN.md](PLAN.md). They stay in Czech word for word, because they are the evidence of what was decided in advance.

- **Question.** Was the Washington bureau better at forecasting the next day’s rain in eight areas of the eastern US in 1926–1941 than in 1896–1910?
- **Measure.** By how many per cent the forecast would reduce the squared error of a simple rule that knows the month and yesterday’s rain, if both periods announced rain equally often. The main number is the difference between the periods, in points. A check uses only “rain yes or no”.
- **Conclusion** (tightened by the addendum before the full reading). Main number and check differ by more than 3 points: inconclusive. 95% interval above zero, estimate at least 3 points and the check’s 90% interval entirely above zero: improved. 90% intervals of both the main number and the check entirely within ±3 points: practically no change. The mirror image of “improved”: got worse. Otherwise: inconclusive.
- **Limits.** At least 90% of sheets usable in each period, program and model agreeing on yes or no in at least 95%, at most 3% errors in the third reading of check entries, forecasts swapped between years giving at most 1 point, and a human finding blind at most 3 errors in 100 entries.
- **Not met as written.** No human made that last check. After the result was known, it was replaced by two language models; the addendum admits this change.
- **First plan.** It was stopped because a mere change of wording shifted its measure by 1.9 to 2.2 points. The second plan said there would be no third.

## What is in the folder

| File | Contents |
|---|---|
| `PLAN.md`, `PLAN-2.md` | first and second plan with addenda |
| `PRAVIDLA-CTENI.md`, `POKYN-CTENAR-*.md` | reading rules and the instructions by which language models read the sheets |
| `kod/ostry.py`, `kod/meritko2.py` | full run and the measure |
| `kod/` | download, text recognition, batches, third reading, artificial forecasts |
| `vysledky/cteni-ostre.csv.gz` | all 84,360 entries: program, second, third and final reading |
| `vysledky/VYSLEDEK-2.json`, `ostry-meze.json` | result and limits |
| `vysledky/cteni-modely/` | check of 100 entries and 30 disputed ones by two models |
| `prepocet/`, `oponent/` | independent recalculation and the critic’s tests |
| `losovani*.csv`, `poradi.csv` | the sheets drawn and their order |

**When the plan was written:** first plan 25 December 2026 23:30, stopped; second (`PLAN-2.md`) 26 December 1:26, corrections after the assessment 1:59, addenda until 7:49, then the calculation. The last addendum, on replacing the human with two models, was written only after the result and says so itself. The times come from the original private repository. This public history is younger and does not prove them on its own.

### Czech names

Programs and result files keep their Czech names. The main ones:

`PRAVIDLA-CTENI` reading rules, `POKYN-CTENAR` instructions for the reader, `ostry` full run, `meritko` measure, `priprava` preparation, `davky` batches, `cteni` reading, `clovek` human, `stanice` stations, `umela` artificial forecasts, `sila` statistical power, `meze` limits, `losovani` random draw, `poradi` order.

Columns in `vysledky/cteni-ostre.csv.gz`: `obdobi` period (1 is 1896–1910, 2 is 1926–1941), `den` day, `oblast` area, `program` first reading, `druhe`, `treti` and `konecne` second, third and final reading, `kontrolni` check entry. In `vysledky/VYSLEDEK-2.json`: `rozdil` difference, `chyba` error, `kontrola_ano_ne` yes-or-no check, `zaver` conclusion, `nerozhodnuto` inconclusive, `stav` status (preliminary until a human meets limit O5).

## Data

| Source | Licence and terms |
|---|---|
| [Daily weather maps](https://library.noaa.gov/weather-climate/daily-weather-maps) | NOAA library, public domain work of the US government. We have modified the data, and NOAA is not responsible for the modifications or for our interpretation. |
| [GHCN-Daily](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily) | NOAA. CC0 according to the [data.gov catalogue](https://catalog.data.gov/dataset/global-historical-climatology-network-daily-ghcn-daily-version-3); the NCEI record asks for this citation: Menne, M. J. et al. (2012): Global Historical Climatology Network – Daily, Version 3. https://doi.org/10.7289/V5D21VHZ |

Downloaded: 25 and 26 December 2026. The data are not distributed here and the licence of this repository does not apply to them.

## How to run the calculation

Run the commands from this folder. You need [uv](https://docs.astral.sh/uv/).

```sh
K='uv run --with rapidfuzz --with numpy --with pillow python'
shasum -a 256 -c vysledky/otisky-po-oprave.txt   # the programs are the ones that ran
$K kod/zkus_pravidla.py                          # test of the reading rules on 42 sentences
$K kod/ostry.py 31                               # needs the whole folder data/plny
```

The whole procedure from the start: `kod/priprava.py` downloads the sheets and recognises the text (requires macOS, `vision.swift` compiled with `swiftc` to `data/nastroje/vision`, `ddjvu` in `data/nastroje/dj/bin/` and `tesseract`), `kod/davky.py` prepares the batches, `kod/cti3.sh` does the third reading.

## What is missing and what cannot be repeated

- **The images of the sheets and the files of the individual readings** are not included (over 25 GB). The final readings of all entries are in `cteni-ostre.csv.gz`, but `ostry.py` does not load them by itself.
- Readings by language models may not come out the same a second time.
- The instructions and outputs of the second reader from the first pilot are not included; the first plan only refers to them.
- No human verified the readings. The file `VYSLEDEK-2.json` therefore marks the result as preliminary.

## Who prepared and checked it

- **Preparation:** AI models prepared the calculations, the checks and the text to the author’s brief.
- **Independent recalculation:** Agrees. A second program for the calculation, written from the plan alone, gave +1.1 points and the same conclusion.
- **Critic:** Also an AI. Verdict: stands after changes to the text. It made publication conditional on a check by a human, which did not take place.
- **What a human verified:** Nothing. No human verified the readings, although the plan required it.
