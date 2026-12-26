# How many kilometres of grassy field boundaries have vanished from the Czech countryside?

Česky: [README.cs.md](README.cs.md)

Study on the website: [vyzkum.kobliha.dev/en/studies/field-boundaries/](https://vyzkum.kobliha.dev/en/studies/field-boundaries/) · stopped, closed 24 December 2026

## Result

As on the website:

> We don’t know. On old aerial photographs we did not find narrow boundaries reliably enough. And for the figures usually quoted, we did not find how they came about.

| Needed | Result | Gap |
|---|---|---|
| find at least 70% of the boundaries | 61% found | short by 9 points |

We put 50 artificial boundaries, 2 m wide, into old aerial photographs and tried to find them. Anyone who finds fewer than 70% of them is losing real boundaries too. We found 61%.

### Rules written in advance

| Rule | Result | Verdict |
|---|---|---|
| At least 70% of artificial boundaries 2 m wide found | 61% | failed |
| At least 60% of the boundaries still standing today found | 62% | passed |
| At most 10% of mere field edges mistaken for a grassy boundary | 6% | passed |
| Two markings differ in length by at most 40% | 7.7% | passed |
| The figures compared count the same thing | different periods, no definition | failed |

### What does not follow from this

- That few boundaries have disappeared. We did not measure how many were lost.
- That 800,000 km is a made-up figure. We just did not find what it was based on.
- Anything about the effect of field boundaries on drought or soil.

### Limitations

- Both passes were made by the same AI model. Agreement says the procedure can be repeated, not that it is right.
- The artificial boundaries may have been less distinct than real ones. Their contrast comes from boundaries that may not lie in exactly the same place on the old photograph as they do today.
- We have not seen the original text behind the figure of 49,000 km; we know it from a citation.

## The plan in brief

This is a summary in English. The binding version is the Czech original, [PLAN.md](PLAN.md) and [PRAVIDLA.md](PRAVIDLA.md). They stay in Czech word for word, because they are the evidence of what was decided in advance.

- **Question.** Have roughly 800,000 km of grassy field boundaries disappeared since the fifties, as the state environmental policy says, or rather 49,000 km, as is cited from a book of 1990?
- **Measure.** The length of grassy or overgrown strips between two fields that are on the old photograph and not on today’s. A mere edge between two fields does not count. The main calculation was to use 600 new squares, corrected for the measured errors, with a 95% interval; a figure would be rejected if it lay outside the interval.
- **Limits for the pilot.** Stop if fewer than 70% of artificial boundaries 2 m wide are found, fewer than 60% of real surviving ones are found, more than 10% of mere field edges are marked as boundaries, or the lengths from two markings differ by more than 40%. If the two figures count different things, reword the question and have it approved again.
- **Rule.** Any one of the four measured limits is enough to stop. No estimate for the whole of Czechia is calculated during the pilot.
- **Marking.** `PRAVIDLA.md` holds the rules for marking the photographs, also in Czech.

## What is in the folder

| File | Contents |
|---|---|
| `PLAN.md`, `PRAVIDLA.md` | plan of the pilot and marking rules |
| `kod/` | random draw of squares, artificial boundaries, sheets for marking, evaluation |
| `vysledky/znacky_A.txt`, `znacky_B.txt` | marks from both passes |
| `vysledky/losovani.csv`, `vyber.csv` | the squares drawn and the reasons for rejection |
| `vysledky/vysledky.json`, `citlivost.json` | evaluation and additional checks |
| `vysledky/klic.sha256` | fingerprints of the key before marking |

**When the plan was written:** `PLAN.md` 24 December 2026 16:51, marking rules (`PRAVIDLA.md`) 16:57 and 17:12, evaluation 17:32. The line “Stav” (status) was added after the result. The times come from the original private repository. This public history is younger and does not prove them on its own.

### Czech names

Programs and result files keep their Czech names. The main ones:

`losovani` random draw, `prehled` overview, `dochovane` surviving boundaries, `umele` artificial boundaries, `listy` sheets, `vyhodnoceni` evaluation, `citlivost` sensitivity, `znacky` marks, `vyber` selection, `klic` key.

Columns in `vysledky/losovani.csv` and `vyber.csv`: `vrstva` stratum, `poradi` order, `kraj` region, `vyska` altitude, `prijato` accepted, `duvod` reason. In `vysledky/vysledky.json`: `mez` boundary, `styk` mere field edge, `dochovaná` surviving, `brázda` furrow.

## Data

| Source | Licence and terms |
|---|---|
| [Historical orthophoto map](https://geoportal.gov.cz/) | CENIA (Czech environmental information agency), CC BY 4.0 |
| [Orthophoto and elevation model DMR 5G](https://geoportal.cuzk.cz/) | ČÚZK (Czech mapping and cadastre office), CC BY 4.0 |
| LPIS, register of landscape features as of 31 December 2023 | Czech Ministry of Agriculture; we have not verified the licence |

Downloaded: 24 December 2026. The data are not distributed here and the licence of this repository does not apply to them.

## How to run the calculation

Run the commands from this folder. You need [uv](https://docs.astral.sh/uv/).

```sh
for s in 01_losovani 03a_dochovane 03b_umele; do uv run --project kod kod/$s.py; done
uv run --project kod kod/03c_listy.py A   # the same for B, then the sheets are marked
uv run --project kod kod/04_vyhodnoceni.py
```

LPIS is downloaded by hand to `data/evp_*/`.

## What is missing and what cannot be repeated

- **The photograph sections and the key to the test windows** are not included; the key contains locations from LPIS, whose licence is unverified. Without the key `04_vyhodnoceni.py` does not run. With the original key it gives `vysledky.json` exactly as it is here.
- The marking was done by an AI model. A new marking may turn out differently.
- We did not add up how many boundaries came out in the squares.

## Who prepared and checked it

- **Preparation:** AI models prepared the calculations, the checks and the text to the author’s brief.
- **Independent recalculation:** None. The study ended before the main calculation.
- **Critic:** No separate assessment is saved in the study folder.
- **What a human verified:** So far we have no record of a human having personally verified anything in this study.
