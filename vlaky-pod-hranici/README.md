# Do Belgian trains arrive suspiciously often just under the delay limit?

Česky: [README.cs.md](README.cs.md)

Study on the website: [vyzkum.kobliha.dev/en/studies/trains-under-the-limit/](https://vyzkum.kobliha.dev/en/studies/trains-under-the-limit/) · stopped, closed 24 December 2026

## Result

As on the website:

> We don’t know. We did not find a list of the stations where delays are measured, and without it there is nothing to compare with.

| Needed | Result | Gap |
|---|---|---|
| a list of measured stations with the date of the change | not found | the whole list was missing |

The first condition was not a number but a document: a list of the stations where punctuality is measured, with the day on which it changed. We did not find it, so the dot stands at the beginning. We did not even open the files with train arrivals.

### Rules written in advance

| Rule | Result | Verdict |
|---|---|---|
| A list of measured stations with the date of the change | not found | failed |
| The limit has a documented effect on money | not formally assessed, documented from 2023 | could not be judged |
| Precision of times, completeness, false tests | not carried out | could not be judged |

### What does not follow from this

- That anyone manipulates arrival times. We did not see a single arrival.
- That nobody manipulates them.
- That the list does not exist. We just did not find it.

### Limitations

- Several documents would not open for us, for example a report by the Court of Audit from 2016. The list may be there.
- That it would also include terminal stations is something we infer from an example in an annex, not from the list itself.

## The plan in brief

This is a summary in English. The binding version is the Czech original, [PLAN.md](PLAN.md). It stays in Czech word for word, because it is the evidence of what was decided in advance.

- **Question.** In Belgium a train is late from 6:00 minutes of delay. Are there more arrivals just under 6:00 than a smooth distribution would give, and only where punctuality is measured?
- **Measure.** δ is the jump at 6:00 for measured arrivals minus the jump for unmeasured arrivals at the same station, on a logarithmic scale. Two-sided 5% test; “no jump” means a 90% interval entirely within ±2%.
- **Conclusion.** p ≤ 0.05 and the interval not entirely within ±2%: a jump exists. p ≤ 0.05 and entirely within: it exists but is negligible. p > 0.05 and entirely within: no jump. Otherwise: undecided.
- **Limits for the pilot.** Seven conditions, P1 to P7, ordered from the cheapest. The first requires a list of the measured stations with the date of every change, taken from documents of Infrabel, SNCB or the state, for a period of at least 6 years.
- **Rule.** “Not found” counts as not met. After the first condition not met the pilot ends, and the data for further steps are not downloaded.

## What is in the folder

| File | Contents |
|---|---|
| `PLAN.md` | plan of the pilot |

**When the plan was written:** 24 December 2026 21:28, the pilot ended the same evening. The times come from the original private repository. This public history is younger and does not prove them on its own.

### Czech names

Programs and result files keep their Czech names. The main ones:

There are no programs or result files. In the plan, `ZASTAVIT` means stop and `POKRAČOVAT` continue.

## Data

| Source | Licence and terms |
|---|---|
| [Infrabel, monthly punctuality files](https://opendata.infrabel.be/explore/dataset/stiptheid-gegevens-maandelijksebestanden/) | CC0; we did not open the files |
| [Annexes to the Infrabel contract](https://mobilit.belgium.be/fr/regulation/annexes-contrat-de-performance-infrabel) | public document, read 24 December 2026 |

Downloaded: no data downloaded. The data are not distributed here and the licence of this repository does not apply to them.

## How to run the calculation

There is nothing to run.

## What is missing and what cannot be repeated

- **There is no code.** The first condition was a document, not a calculation, and it was not met. So no program was written and the data stayed closed.

## Who prepared and checked it

- **Preparation:** AI models prepared the calculations, the checks and the text to the author’s brief.
- **Independent recalculation:** None. The study ended before the data were opened.
- **Critic:** The proposal was assessed before the pilot, but the assessment is not saved separately in the study folder.
- **What a human verified:** So far we have no record of a human having verified anything in this study with their own hands.
