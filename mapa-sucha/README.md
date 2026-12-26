# Does it matter who happens to be drawing the drought map?

Česky: [README.cs.md](README.cs.md)

Study on the website: [vyzkum.kobliha.dev/en/studies/drought-map/](https://vyzkum.kobliha.dev/en/studies/drought-map/) · stopped, closed 24 December 2026

## Result

As on the website:

> We don’t know. We needed at least eight authors with enough shifts and found seven.

| Needed | Result | Gap |
|---|---|---|
| at least 8 authors who served 40 times | 7 authors | one author short |

We decided in advance that we needed at least 8 people with 40 or more shifts. Fewer people would not support a conclusion about “the people who draw the map”. There were 7. The eighth had 32 shifts.

### Rules written in advance

The most important of them. All the others passed.

| Rule | Result | Verdict |
|---|---|---|
| Signature read from the image and from the text differs for at most 1 of 60 maps | 0 | passed |
| Author unknown in at most 5% of weeks | 3.6% | passed |
| At least 300 changes of author | 832 | passed |
| At least 8 authors with 40 shifts | 7 | failed |
| False alarms at most 8% | 6.3% | passed |
| Detectable difference at most 2 points | 0.8 | passed |

### What does not follow from this

- That the author does not matter. The main calculation never took place.
- That the author does matter. We did not see even a hint, because we did not look.
- Anything about individual authors. We do not publish their deviations or numbers of shifts by name.

### Limitations

- The signature may belong to one of a pair who prepared the map. It does not tell you who actually drew it.
- The maps in the archive do not date from the time of publication; the signature may have been added to them by the database.
- For 596 weeks with a single name in the summary, the signature was not downloaded. In the 80 weeks we checked, it always agreed.

## The plan in brief

This is a summary in English. The binding version is the Czech original, [PLAN.md](PLAN.md) and [zkouska-1/PLAN.md](zkouska-1/PLAN.md). They stay in Czech word for word, because they are the evidence of what was decided in advance.

- **Question.** When the signed authors of the US Drought Monitor take over from one another, does the map shift systematically according to who takes over and who leaves, by more than the weather and the previous map would explain?
- **Measure.** The jump at each change of author: the actual minus the predicted weekly change of the drought index DSCI in nine regions. The real rota is compared with 9,999 shuffled ones, one-sided at 5%. The size is given by τ, how much authors’ leanings vary from one to another (standard deviation); the smallest τ of interest is 2 points.
- **Conclusion.** Main test and the confirmation from even and odd years both p ≤ 0.05: the signed author matters. Main test only: a hint without confirmation. Main test above 0.05: differences are small at most if the upper bound of τ is below 2 points, otherwise inconclusive.
- **Limits for the pilot.** Among others: at most 1 mismatch in 60 signatures read, author unknown in at most 5% of weeks, at least 300 changes of author, at least 8 authors with 40 or more shifts, false findings at most 8%, detectable τ at most 2 points. Any condition not met means stop.
- **Second attempt.** The first plan was stopped because the first name in the summary matched the signature in only 53 of 100 weeks. The second plan did not relax any limit and said in advance that failing the limit on authors again would end the study.

## What is in the folder

| File | Contents |
|---|---|
| `zkouska-1/` | first plan, the programs of the time and the result (53 of 100 weeks) |
| `PLAN.md` | second plan, author taken from the signature on the map |
| `kod/` | programs of the second pilot; `hlavni.py` never ran on the real rota |
| `vysledky/zkouska-2.json` | summary numbers of the second pilot |

**When the plan was written:** first plan (`zkouska-1/PLAN.md`) 24 December 2026 21:19, first pilot ended 22:15; second plan (`PLAN.md`) 22:22, second pilot 22:59. The times come from the original private repository. This public history is younger and does not prove them on its own.

### Czech names

Programs and result files keep their Czech names. The main ones:

`zkouska` pilot, `hlavni` main, `stahni` download, `testy` tests, `podpisy` signatures, `pocasi` weather, `jmena` names.

Fields in `vysledky/zkouska-2.json`: `a_cteni_z_obrazu` reading from the image, `b_uplnost` completeness, `autor_neznamy` author unknown, `autoru_s_40_sluzbami` authors with 40 shifts, `c_rozpis_a_pocasi` rota and weather, `d_predpoved` prediction, `e_falesne_a_citlivost` placebo tests and sensitivity.

## Data

| Source | Licence and terms |
|---|---|
| [U.S. Drought Monitor](https://droughtmonitor.unl.edu/) | The U.S. Drought Monitor is jointly produced by the National Drought Mitigation Center at the University of Nebraska-Lincoln, the U.S. Department of Agriculture, the National Oceanic and Atmospheric Administration and NASA. Data courtesy of NDMC. |
| [NOAA nClimGrid-Daily](https://doi.org/10.25921/c4gt-r169) | NOAA, no restrictions, asks for a citation |

Downloaded: 24 December 2026. The data are not distributed here and the licence of this repository does not apply to them.

## How to run the calculation

Run the commands from this folder. You need [uv](https://docs.astral.sh/uv/).

```sh
mkdir -p zkouska-1/data
python zkouska-1/kod/stahni.py jmena   # then the same with mapa, pocasi, podpisy
uv run --no-project --with numpy --with numba python zkouska-1/kod/zkouska.py
cp -R zkouska-1/data data              # the second pilot builds on the signatures from the first
python kod/stahni.py podpisy
uv run --no-project --with numpy --with numba python kod/zkouska.py
```

Requires `pdftotext`, `pdftoppm` and `tesseract`.

## What is missing and what cannot be repeated

- **We do not publish the names of the map’s authors, their rota or the numbers of shifts of individual people by name.** When run, the programs download them from the public website to `data/`.
- Nobody has calculated the main result.

## Who prepared and checked it

- **Preparation:** AI models prepared the calculations, the checks and the text to the author’s brief.
- **Independent recalculation:** None. The study ended before the main calculation, so there is nothing to recalculate.
- **Critic:** No separate assessment is saved in the study folder.
- **What a human verified:** So far we have no record of a human having personally verified anything in this study.
