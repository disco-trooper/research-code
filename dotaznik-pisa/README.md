# Does the PISA questionnaire partly just capture pupils’ mood right after the test?

Česky: [README.cs.md](README.cs.md)

Study on the website: [vyzkum.kobliha.dev/en/studies/pisa-questionnaire/](https://vyzkum.kobliha.dev/en/studies/pisa-questionnaire/) · stopped, closed 24 December 2026

## Result

As on the website:

> We don’t know. Some pupils were given harder questions at random, but the test hardly felt any harder to them.

| Needed | Result | Gap |
|---|---|---|
| at least 0.05 standard deviations | 0.038 | short by a quarter |

We asked: did the test feel harder to those who got harder questions? For it to make sense to look for a trace in the other answers, the feeling of difficulty would have to differ by at least 0.05 standard deviations. It differed by 0.038, with an error of 0.003.

### Rules written in advance

| Rule | Result | Verdict |
|---|---|---|
| Shares of the draw correct to within 2 points | at most 0.31 points | passed |
| Background of pupils in the two branches the same to within 0.05 SD | at most 0.006 | passed |
| Difference in success rate at least 8 points | 9.07 | passed |
| Feeling of difficulty differs by at least 0.05 SD | 0.038 | failed |
| Missing questionnaires differ by at most 1 point | 0.18 | passed |
| Error of the estimate at most 0.010 SD | 0.0035 | passed |

### What does not follow from this

- That the PISA questionnaire is fine. We neither calculated nor saw the main result.
- That it is distorted. We did not establish that either.
- Anything about how Czech pupils read.

### Limitations

- For 16,403 pupils there is no record of performance in the introductory part, so they could not be classified. Most of them are from the United Arab Emirates.
- We weighted the indicator equally for every pupil. With OECD weights the difference is even smaller, 0.026.

## The plan in brief

This is a summary in English. The binding version is the Czech original, [PLAN.md](PLAN.md). It stays in Czech word for word, because it is the evidence of what was decided in advance.

- **Question.** Do pupils who were given harder reading at random answer questions about their own reading ability differently from pupils with easier reading?
- **Measure.** The difference in `SCREADCOMP` between the harder and the easier first branch within country × introductory part × performance group. Two-sided 5% test; a difference within ±0.02 SD would count as negligible. This was to be calculated only after the pilot.
- **Limits for the pilot.** Stop if the shares of the draw differ from the rule by more than 2 points or the pupils’ background by more than 0.05 SD; if the difference in success rate is below 8 points per hour of reading test; if the perceived difficulty differs by less than 0.05 SD; if missing questionnaires differ by more than 1 point; or if the error of the estimate is above 0.010 SD.
- **Rule.** Any one of these is enough to stop. During the pilot the answers that mattered stayed hidden.

## What is in the folder

| File | Contents |
|---|---|
| `PLAN.md` | plan of the pilot |
| `kod/` | download, loading with the answers hidden, pilot |
| `vysledky/zkouska.json` | all the numbers of the pilot |
| `vysledky/sha256.txt` | fingerprints of the downloaded files |

**When the plan was written:** 24 December 2026 16:56, the pilot ended 17:16. The line “Stav” (status) was added after the result. The times come from the original private repository. This public history is younger and does not prove them on its own.

### Czech names

Programs and result files keep their Czech names. The main ones:

`stahni` download, `nacti` load, `zkouska` pilot, `spust` run.

Fields in `vysledky/zkouska.json`: `vzorek` sample, `los` random draw, `puvod_SD` background in SD, `uspesnost_b` success rate in points, `nedosazene_ulohy` questions not reached, `PISADIFF_SD` perceived difficulty in SD, `slabí`, `střední`, `silní` weak, average and strong readers, `vse` all.

## Data

| Source | Licence and terms |
|---|---|
| [PISA 2018](https://www.oecd.org/en/data/datasets/pisa-2018-database.html), student questionnaire and cognitive file | OECD, [terms of use](https://www.oecd.org/en/about/terms-conditions.html), citation required |

Downloaded: 24 December 2026. The data are not distributed here and the licence of this repository does not apply to them.

## How to run the calculation

Run the commands from this folder. You need [uv](https://docs.astral.sh/uv/).

```sh
sh kod/spust.sh
```

## What is missing and what cannot be repeated

- There is no program for the main result. The study ended before it.
- OECD data are not distributed here; they can be downloaded without registration.

## Who prepared and checked it

- **Preparation:** AI models prepared the calculations, the checks and the text to the author’s brief.
- **Independent recalculation:** None. The study ended before the main calculation.
- **Critic:** No separate assessment is saved in the study folder.
- **What a human verified:** So far we have no record of a human having personally verified anything in this study.
