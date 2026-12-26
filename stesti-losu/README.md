# Does a lucky draw still show in a tennis career five years later?

Česky: [README.cs.md](README.cs.md)

Study on the website: [vyzkum.kobliha.dev/en/studies/luck-of-the-draw/](https://vyzkum.kobliha.dev/en/studies/luck-of-the-draw/) · completed, closed 26 December 2026

## Result

As on the website:

> When the draw gives a tennis player at the start of a career easier opponents, five years later it hardly shows in their chance of still playing in the main draw of a tournament, at any level: for a usual draw the difference is most likely less than three tenths of a percentage point, on a chance of about forty per cent. That does not rule out a small advantage, and we have not proved zero.

| Needed | Result | Gap |
|---|---|---|
| an effect above 2.5 points | +0.64 points | short by 1.86 |

We decided in advance that a large effect meant 2.5 percentage points per win that a player would expect to gain thanks to the draw. The result was +0.64, and the whole interval lies below the line. It is a conversion to one whole win; a usual draw gave about a seventh of a win.

### What does not follow from this

- That luck plays no part. A lasting advantage of around one percentage point per win is well compatible with the data.
- Anything about the effect of winning itself. The draw also changes the opponent, from whom a player may learn.
- Anything about the end of a career, individual players or life outside tennis.

### Limitations

- The study would fail to detect an effect of one point in about two thirds of cases.
- We are talking about starts, not about the average player. When the critic gave every player equal weight, the result was +1.54 (+0.26 to +2.78). But that test overstates the effect.
- 37% of tournaments dropped out, mainly because of incomplete data on seeding and the draw sheet. The program also excluded draw sheets with byes, which the plan did not state explicitly. A recalculation with them did not change the conclusion.
- The fifth year is not the whole story. The critic’s average for years 6 to 8 was +1.31 (+0.22 to +2.44). That is an additional look, taken only after the main result.
- The data are a copy. The original repository has disappeared, and agreement with it cannot be verified. The author of the data is Jeff Sackmann, and his [CC BY-NC-SA 4.0 licence](https://creativecommons.org/licenses/by-nc-sa/4.0/) allows only non-commercial use.

## The plan in brief

This is a summary in English. The binding version is the Czech original, [PLAN.md](PLAN.md). It stays in Czech word for word, because it is the evidence of what was decided in advance.

- **Question.** By how many points does one extra win, given to a beginner by the draw in one of their first ten tournaments, change the chance that they will be playing in a main draw in the fifth year?
- **Measure.** Luck is the expected number of wins with the actual draw minus the average over 2,000 new draws. The outcome is at least one main-draw match, at any level of tournament, 1,462 to 1,826 days after the start of the tournament. The main number is the slope of the outcome on luck, with a 95% interval from 2,000 new draws.
- **Conclusion** (addendum 2, which replaced the original table before the run). Interval entirely above zero: a lucky draw helps. Entirely below: it harms. Includes zero and lies entirely within ±2.5 points: “we rule out a large effect”, with the note that zero has not been proved. Otherwise: we don’t know.
- **Check.** The same calculation on the year *before* the tournament. If its 99% interval does not include zero, the main result is not valid.
- **Limits for the pilot.** Among others: average luck with |t| at most 3, two independently written programs differing by more than 0.01 in at most 1% of rows, and a smallest detectable effect of at most 2.5 points.
- **Safeguards.** Additions are descriptive and must not change the conclusion. The full run happens once.

## What is in the folder

| File | Contents |
|---|---|
| `PLAN.md` | plan with three addenda |
| `kod/beh.py`, `kod/jadro.py`, `kod/data.py`, `kod/priprava.py` | full run |
| `kod/zkouska.py`, `kod/druhy.py`, `kod/test_studie.py` | pilot, second program and tests on artificial data |
| `prepocet/` | independent recalculation and analysis of the difference |
| `oponentura-vysledku/` | five tests by the critic, written in advance, and their program |
| `soucty.sha256` | fingerprints of the downloaded files |

**When the plan was written:** 26 December 2026 1:51, addenda 2:07 and 2:30, calculation 2:31. The times come from the original private repository. This public history is younger and does not prove them on its own.

### Czech names

Programs and result files keep their Czech names. The main ones:

`beh` full run, `jadro` core, `priprava` preparation, `zkouska` pilot, `druhy` second program, `test_studie` tests, `prepocet` recalculation, `rozdil` difference, `oponentura-vysledku` the critic’s assessment of the result, `soucty` checksums.

The options `--ostry` and `testy` start the full run and the tests on artificial data.

## Data

| Source | Licence and terms |
|---|---|
| [Jeff Sackmann: tennis_atp and tennis_wta](https://huggingface.co/datasets/Aneeshers/tennis-sackmann-archive), copy at version `8ac86f7c` | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), non-commercial use only |

Downloaded: 26 December 2026. The data are not distributed here and the licence of this repository does not apply to them.

## How to run the calculation

Run the commands from this folder. You need [uv](https://docs.astral.sh/uv/).

```sh
mkdir -p data/surova && sh kod/stahni.sh
git diff --exit-code soucty.sha256   # the same data as at the time
kod/spust.sh testy                   # artificial data
kod/spust.sh beh.py --ostry
uv run --no-project --with polars --with numpy --with numba python prepocet/prepocet.py
uv run python oponentura-vysledku/testy.py data
```

Requires about 3.5 GB of memory and 2.5 GB of disk space.

## What is missing and what cannot be repeated

- **The output files of the calculation** are not included. The data are licensed under CC BY-NC-SA and we are not sure whether that would also extend to derived tables. The summary figures are above and on the website.
- The original repository of the data’s author has disappeared, so the copy cannot be checked against the original.
- The licence of this repository does not apply to the data or to anything you produce from them with the program.

## Who prepared and checked it

- **Preparation:** AI models prepared the calculations, the checks and the text to the author’s brief.
- **Independent recalculation:** Agrees. An AI in a separate run wrote its own program from the plan alone and got +0.53 (−0.78 to +1.82).
- **Critic:** Also an AI, in another separate run. Verdict: stands after changes to the text. The opening answer is a sentence from the assessment.
- **What a human verified:** So far we have no record of a human having personally verified anything in this study.
