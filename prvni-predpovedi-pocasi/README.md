# Could the first weather forecaster do better than “tomorrow, same as today”?

Česky: [README.cs.md](README.cs.md)

Study on the website: [vyzkum.kobliha.dev/en/studies/first-weather-forecasts/](https://vyzkum.kobliha.dev/en/studies/first-weather-forecasts/) · stopped, closed 25 December 2026

## Result

As on the website:

> We don’t know. The old sheets can be read, but the calculation did not pass its own check, so we did not let it loose on the real data.

| Needed | Result | Gap |
|---|---|---|
| deviation of at most ±1 point | 1.4 points in the worst case | error two fifths larger than allowed |

We invent a forecaster who knows only the usual wind. He should not beat anyone; his lead should be zero, within ±1 point. In three versions of artificial weather it was 1.2, 1.4 and 0.8. The dot shows the worst case.

### Rules written in advance

The most important of them. The first three were measured on the old sheets, the others on artificial weather.

| Rule | Result | Verdict |
|---|---|---|
| Two transcriptions of a forecast agree for at least 90% | 91.1% | passed |
| Two transcriptions of the morning wind agree for at least 90% | 100% | passed |
| The direction is usable in at least 70% of forecasts | 89% | passed |
| Detectable difference at most 6 points | at most 5.8 | passed |
| The interval contains the truth in 92–98% of trials | 94–97% | passed |
| Someone who knows only the usual wind comes out within ±1 point | up to 1.4 | failed |

### What does not follow from this

- That FitzRoy forecast badly, or that he forecast well. We did not calculate the success rate.
- Anything about his storm warnings. We did not examine those.
- That the question has no answer. With a different check it would be possible to start again, but with a new plan.

### Limitations

- The forecast applied to the whole day; the measurement is from eight in the morning. Even a good forecaster would lose some points on that.
- Some sheets have corrections in colour. We do not know whether they were made before publication or only in the afternoon.
- Only programs have read the sheets, no human so far.

## The plan in brief

This is a summary in English. The binding version is the Czech original, [PLAN.md](PLAN.md), [zkouska-2/PLAN.md](zkouska-2/PLAN.md) and [zkouska-1/PLAN.md](zkouska-1/PLAN.md). They stay in Czech word for word, because they are the evidence of what was decided in advance.

- **Question.** Did Robert FitzRoy determine the wind direction at 8 o’clock the next morning better than a simple rule?
- **Measure.** δ is FitzRoy’s share of hits minus the share of a rival that combines “tomorrow as today” with the usual wind for the month, always with an equally wide sector.
- **Conclusion.** A 95% interval without zero means better or worse, and “slightly” if the whole 90% interval stays within 5 points. If it includes zero: “practically the same” when the whole 90% interval is within ±5 points, otherwise inconclusive. Safeguards for corrected fields and air pressure can make the result inconclusive.
- **Limits on artificial weather.** Reversed directions within 0.5 points, a forecaster who knows only the usual wind within ±1 point, smallest detectable difference up to 6 points, bias up to 1 point and coverage of 92–98%.
- **Rule.** An error in the code may be corrected once. If a limit fails after that: stop. The supplement of 25 December 2026 records the single permitted correction before it was run.
- **Full run.** The plan also sets six limits, L1 to L6, for the full run, which never took place.
- **Earlier versions.** The first pilot ended because two transcriptions agreed on only 43% of forecasts. The second met all eleven of its limits. The third plan followed the critic’s assessment and added the condition that then failed.

## What is in the folder

| File | Contents |
|---|---|
| `PLAN.md`, `zkouska-2/PLAN.md`, `zkouska-1/PLAN.md` | third, second and first plan |
| `PRAVIDLA-TEXTU.md` | how the text of a forecast is converted into numbers |
| `kod/` | programs of the second pilot and of the tests on artificial weather; the main test did not run on real data |
| `zkouska-1/` | programs, rules and results of the first pilot (43%) |
| `vysledky/zkouska2.json` | agreement between transcriptions in the second pilot (91.1%) |
| `vysledky/umela-3-po-oprave.json` | the condition that was not met (1.2, 1.4 and 0.8 points) |
| `losovani.csv` | days drawn for the full run |

**When the plan was written:** first plan 24 December 2026 22:58 (`zkouska-1/PLAN.md`), second 25 December 2:33 (`zkouska-2/PLAN.md`), third 3:58 and supplement 4:09 (`PLAN.md`), end 4:18. The times come from the original private repository. This public history is younger and does not prove them on its own.

### Czech names

Programs and result files keep their Czech names. The main ones:

`PRAVIDLA-TEXTU` rules for the text, `losovani` random draw, `prepis` transcription, `rozhodci` arbiters, `rozrizni` cutting the images, `shoda` agreement, `tlak` pressure, `vitr` wind, `umela` artificial weather, `vyhodnot` evaluation, `zkouska` pilot, `po-oprave` after the correction, `pred-opravou` before the correction.

Columns in `losovani.csv`: `mesic` month, `poradi` order, `datum` date, `skupina` group (`hlavni` main). In `vysledky/umela-3-po-oprave.json`: `chyba` error, `kryti` coverage, `zkresleni` bias, `prumer` mean, `obvykly` a forecaster who knows only the usual wind, `mdd` smallest detectable difference.

## Data

| Source | Licence and terms |
|---|---|
| [Daily weather reports](https://digital.nmla.metoffice.gov.uk/SO_8b73c30c-dd68-462a-8046-596fb60ef9be/) | Met Office, Open Government Licence |
| [Air pressure from the same years](https://zenodo.org/records/11001125) | Zenodo, CC BY 4.0 |

Downloaded: 24 and 25 December 2026. The data are not distributed here and the licence of this repository does not apply to them.

## How to run the calculation

Run the commands from this folder. You need [uv](https://docs.astral.sh/uv/).

```sh
uv run --no-project --with numpy --with pillow python kod/umela.py   # artificial weather, needs no data
```

The sheets are downloaded by hand in a browser, month by month, to `data/`. The transcriptions called language models through the tools `omp` and `agy`.

## What is missing and what cannot be repeated

- **The transcriptions of the sheets** were not saved to version history and are not included; only totals remain. A new transcription by the same models may not come out the same.
- We did not calculate the success rate of FitzRoy’s forecasts.

## Who prepared and checked it

- **Preparation:** AI models prepared the calculations, the checks and the text to the author’s brief.
- **Independent recalculation:** None. The study ended before the main calculation.
- **Critic:** Verdict: run after corrections. The corrections have been made, but one of the new conditions was not met.
- **What a human verified:** So far we have no record of a human having personally verified anything in this study.
