# Do things that have been getting cheaper keep getting cheaper?

Česky: [README.cs.md](README.cs.md)

Study on the website: [vyzkum.kobliha.dev/en/studies/falling-costs/](https://vyzkum.kobliha.dev/en/studies/falling-costs/) · completed, closed 26 December 2026

## Result

As on the website:

> Things that were getting cheaper than others in European shops tended to go on doing so over roughly the next decade. We do not know exactly how much of the head start they kept: the estimate is three quarters, but anything from just under half to all of it is possible. For prices straight from producers we did not establish that it lasts. The main calculation does not include electronics, energy and medicines.

| Needed | Result | Gap |
|---|---|---|
| the whole interval above 0.5 | 0.63, interval from 0.40 | short by 0.10 |

The number says what part of the head start lasted: 1 is all of it, 0 is nothing. We would write that most of it lasts only if the whole interval were above a half. The two sets of prices together gave 0.63 (0.40 to 0.86). The dot is the lower end of the interval.

### What does not follow from this

- Why the head start lasted. Countries share a market, imports from China and expensive energy, and our test does not separate these.
- Who is right in the dispute over future prices of technology. Neither batteries nor solar panels are in the data.
- That most of the head start lasts or disappears, or anything about an individual thing, company or country.
- Anything about the world outside Europe.

### Limitations

- The two sets of prices diverge, and the main number is their average. Prices in shops carry three quarters of the weight.
- There are only 15 independent groups of goods.

## The plan in brief

This is a summary in English. The binding version is the Czech original, [PLAN.md](PLAN.md). It stays in Czech word for word, because it is the evidence of what was decided in advance.

- **Question.** How much of the head start by which a thing got cheaper than others over about ten years lasts into the next period?
- **Measure.** S compares the past pace in one country with the next pace in another, over all pairs of different countries: 1 means all of the head start lasts, 0 none. The main number is a weighted average of consumer and producer prices, with weights and the width of the interval locked in the pilot. Z is the value that a perfectly constant pace would give; it was locked at 0.674.
- **Conclusion** (the first row that applies). The two sets differ by more than 0.5, or three-year boundaries or an end in 2019 shift S by more than 0.25: no main conclusion. Interval entirely above 0.5: most of the head start lasted. Entirely below 0.5: most of it disappeared. Contains 0.5 and lies above 0 and below Z: both camps are wrong. Above 0 but not below Z: only the complete turnover of winners is refuted. Below Z but not above 0: only the constant pace is refuted. Otherwise: we don’t know.
- **Limits for the pilot.** Among others: two programs reading the data identically for at least 99.5% of values, “we don’t know” and “no conclusion” together in at most 20% of artificial worlds, and the wrong side of 0.5 in at most 5%.
- **Left out in advance.** Health, energy and electronics. S with electronics is shown next to the result.

## What is in the folder

| File | Contents |
|---|---|
| `PLAN.md` | plan with two addenda |
| `kod/ostry.py`, `kod/jadro.py`, `kod/data.py` | full run |
| `kod/zkouska.py`, `kod/svety.py`, `kod/test_ostry.py` | pilot, artificial worlds and tests |
| `kod/cteni2.js`, `kod/porovnej.py` | second reading of the data, from a different interface |
| `kod/prepocet.py` | independent recalculation |
| `vysledky/ostry/` | results of the full run |
| `vysledky/zamek.json`, `otisky-po-oprave.txt` | fingerprints of the data and programs before the run |
| `vysledky/oponentura-*/` | programs and outputs of the critics |

**When the plan was written:** 26 December 2026 1:56, addenda 2:09 and 2:21, calculation 2:21. The times come from the original private repository. This public history is younger and does not prove them on its own.

### Czech names

Programs and result files keep their Czech names. The main ones:

`ostry` full run, `jadro` core, `svety` artificial worlds, `zkouska` pilot, `cteni` reading, `porovnej` compare, `prepocet` recalculation, `losuj` random draw, `zamek` lock, `sila` statistical power, `oponentura` critique.

Files in `vysledky/ostry/`: `hlavni` main result, `souhrn` summary, `jen_zbozi` goods only, `s_elektronikou` with electronics, `konec_2019` ending in 2019, `tri_roky` three-year boundaries, `poradi` ranks, `desetina` the tenth getting cheaper fastest, `predpoved` prediction, `bez_…` without. Fields: `S_sad` S of each set, `chyba` error, `veta` the sentence chosen, `spotrebitel` and `vyrobce` consumer and producer prices.

## Data

| Source | Licence and terms |
|---|---|
| [Eurostat, consumer prices (prc_hicp_aind)](https://ec.europa.eu/eurostat/databrowser/view/prc_hicp_aind/default/table) and [producer prices (sts_inppd_a)](https://ec.europa.eu/eurostat/databrowser/view/sts_inppd_a/default/table) | © European Union, [reuse with acknowledgement of the source](https://ec.europa.eu/eurostat/web/main/help/copyright-notice). We have modified the data. Eurostat is not responsible for the modifications or for our interpretation. |
| Bank of Japan, producer prices | check only; source: Bank of Japan, commercial reproduction of the data only with the bank’s permission |
| Statistics Canada, table 18-10-0266 | check only; Statistics Canada Open Licence. Adapted from Statistics Canada, Table 18-10-0266, 26 December 2026. This does not constitute an endorsement by Statistics Canada of this product. |
| Statistics Sweden (SCB) | check of the reading only; CC0 |

Downloaded: 26 December 2026. The data are not distributed here and the licence of this repository does not apply to them.

## How to run the calculation

Run the commands from this folder. You need [uv](https://docs.astral.sh/uv/).

```sh
K='uv run --no-project --with numpy --with pandas python'
$K kod/zkouska.py                # downloads the data and verifies them
$K kod/test_ostry.py
$K kod/ostry.py --schvaleno
$K kod/prepocet.py data
```

The program skips finished steps in `vysledky/ostry/`. To calculate again, delete the folder.

## What is missing and what cannot be repeated

- Eurostat keeps correcting its data. After a new download the program stops, because the fingerprints in `zamek.json` do not match.
- The data are not distributed.

## Who prepared and checked it

- **Preparation:** AI models prepared the calculations, the checks and the text to the author’s brief.
- **Independent recalculation:** Agrees. An AI in a separate run wrote a program from the plan alone and got the same number, interval 0.41 to 0.85.
- **Critic:** Also an AI, in another separate run. Verdict: stands after changes to the text. The opening answer is a sentence from the assessment.
- **What a human verified:** So far we have no record of a human having verified anything in this study with their own hands.
