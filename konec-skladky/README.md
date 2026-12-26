# Does a landfill close in the year its operator reported?

Česky: [README.cs.md](README.cs.md)

Study on the website: [vyzkum.kobliha.dev/en/studies/landfill-closure/](https://vyzkum.kobliha.dev/en/studies/landfill-closure/) · stopped, closed 24 December 2026

## Result

As on the website:

> We don’t know, and we asked the wrong question. Where it was possible to find out what the reported year means, it was not a promise to close but the year when the permitted space runs out.

| Needed | Result | Gap |
|---|---|---|
| meaning of the year determined for at least 14 of 20 landfills | for 9 | five landfills short |

First we had to find out what the reported year means at all. For 20 randomly drawn landfills we looked for permits and reports. We needed a clear answer for at least 14; we got one for 9.

### Rules written in advance

The eighth rule guarded the calculation of the interval. It narrowly failed the first time, and passed after the program was corrected.

| Rule | Result | Verdict |
|---|---|---|
| Meaning of the year determined for at least 14 of 20 | 9 of 20 | failed |
| One meaning prevails in at least 70% | 89% | passed |
| Later status unknown for at most 10% | 6.0% | passed |
| Tonnes delivered verified for at least 25 of 40 | 11 | failed |
| Tonnes missing for at most 5% of open landfills | 6.0% | failed |
| Detectable difference at most 15 points | 16.0 | failed |
| An independent state record of the landfill’s status | measurement not completed | could not be judged |

### What does not follow from this

- That operators lie or that they promised anything.
- That landfills close late. We did not calculate the share of dates that were met.
- Anything about small landfills that report nothing to the authority, or about landfills in Czechia.

### Limitations

- The conclusion about the meaning of the year rests on nine landfills. Without two weaker pieces of evidence there would be 7.
- The evidence was allowed to differ from the reported year by at most 2 years. With double the tolerance, no more than 13 would have been determined, still below the line.
- While searching, we also glimpsed the later status of about eight landfills. We did not add it up, but it was not completely hidden.

## The plan in brief

This is a summary in English. The binding version is the Czech original, [PLAN.md](PLAN.md). It stays in Czech word for word, because it is the evidence of what was decided in advance.

- **Question.** Of the US landfills that in 2011 reported closure in 2012–2021, how many stopped accepting waste no later than one year after the reported year? Before that: what does the reported year mean?
- **Measure.** The share of such landfills with a 95% interval widened for landfills that share an owner. A landfill counts as stopped if in the second year after the date it took in at most 1% of its 2011 tonnes, or if an earlier report marked it as closed and later tonnes do not contradict that.
- **Conclusion.** Interval entirely above 75%: the year usually comes true. Entirely below 50%: it mostly does not. Otherwise: in between, or inconclusive. It must hold with all unknown landfills counted as closed and again as open.
- **Limits for the pilot.** Eight rules, P1 to P8. Among others: meaning of the year determined for at least 14 of 20 landfills and one meaning prevailing in at least 70%, status unknown for at most 10%, tonnes checked against state records for at least 25 of 40, tonnes missing for at most 5% of open landfills, smallest detectable difference at most 15 points, and an independent state record for at least 15 of 20.
- **Rule.** Continue only if all rules pass. If the year mostly means that permitted or built space is full, the question of the full run changes to how often that means closure.

## What is in the folder

| File | Contents |
|---|---|
| `PLAN.md` | plan of the pilot |
| `kod/` | download, completeness, false tests; the main calculation did not run on real data |
| `vysledky/vyznam.csv` | year reported to the authority, year according to the evidence and the meaning determined for 20 landfills |
| `vysledky/uplnost.json` | completeness, false tests and the detectable difference |
| `vysledky/test_hlavni*.json` | test of the interval before the correction and after it |

**When the plan was written:** 24 December 2026 22:56, the pilot ended 23:11. The times come from the original private repository. This public history is younger and does not prove them on its own.

### Czech names

Programs and result files keep their Czech names. The main ones:

`doklad` evidence, `hlavni` main, `spolecne` shared functions, `stahni` download, `uplnost` completeness, `vyznam` meaning.

Columns in `vysledky/vyznam.csv`: `poradi` order, `epa_rok` year reported to the EPA, `doklad_rok` year according to the evidence, `vyznam` meaning: `A` permitted capacity, `B` capacity including a planned expansion, `C` only the parts already built, `D` something else, `N` could not be determined.

## Data

| Source | Licence and terms |
|---|---|
| [EPA Envirofacts](https://www.epa.gov/enviro/envirofacts-data-service-api), landfill reports 2011–2023 | US EPA, [generally public domain](https://edg.epa.gov/data/EPA_Data_License.html) |

Downloaded: 24 December 2026. The data are not distributed here and the licence of this repository does not apply to them.

## How to run the calculation

Run the commands from this folder. You need [uv](https://docs.astral.sh/uv/).

```sh
for r in $(seq 2011 2023); do python kod/stahni.py info:$r tuny:$r; done; python kod/stahni.py zarizeni:2011
python kod/uplnost.py
python kod/hlavni.py --test
```

Python 3.12 is enough, with no other libraries.

## What is missing and what cannot be repeated

- **We left the names of the landfills and links to the evidence** out of `vyznam.csv`. The order of landfills is set by `kod/spolecne.py`, so they can be traced from EPA data.
- **The comparison of tonnes with state records** (11 of 40) is not included, as it rests on individual landfills.
- State permits and reports were searched for one by one by an AI model and are not distributed.

## Who prepared and checked it

- **Preparation:** AI models prepared the calculations, the checks and the text to the author’s brief.
- **Independent recalculation:** None. The study ended before the main calculation.
- **Critic:** The assessment of the proposal led to a stricter check of the tonnes; it is not saved separately in the study folder.
- **What a human verified:** So far we have no record of a human having personally verified anything in this study.
