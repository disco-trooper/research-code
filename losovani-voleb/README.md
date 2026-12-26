# Does the mayor draw number one when their own office holds the draw?

Česky: [README.cs.md](README.cs.md)

Study on the website: [vyzkum.kobliha.dev/en/studies/ballot-draw/](https://vyzkum.kobliha.dev/en/studies/ballot-draw/) · completed, closed 24 December 2026

## Result

As on the website:

> We did not find an excess of number ones. That does not mean every single draw was fair.

| Needed | Result | Gap |
|---|---|---|
| at least 578 first places | 562 | short by 16 |

The left edge is pure chance, that is 542 first places. Only from 578 upwards would chance produce it in at most five cases in a hundred. Sitting mayors had 562.

### Rules written in advance

The pilot at the start checked whether the registers can be relied on. Three conditions passed, the fourth did not, and so the question was narrowed: we do not ask why, only whether.

| Rule | Result | Verdict |
|---|---|---|
| At least 90 of 100 mayors identified correctly | 98 | passed |
| At most 5% of the records of the draw disagree with the register | 0 of 25 | passed |
| At least 2,400 usable draws | 3,127 | passed |
| Order in which the lists were submitted known for at least 15 of 50 towns | 8 | failed |

### What does not follow from this

- That every draw was random. Individual cases get lost in the total.
- Anything about a particular municipality or a particular person. We do not publish names, because these data give no grounds for suspecting anyone.
- Anything about how many votes first place brings.

### Limitations

- We do not know how many mayors the rule missed. In 452 draws it found none; some of them were most likely not standing.
- The year 2026 on its own came out high, 96 number ones against an expected 79. It is one of 12 secondary tests and does not change the conclusion.
- We left out elections held outside the regular term.

## The plan in brief

This is a summary in English. The binding version is the Czech original, [PLAN.md](PLAN.md). It stays in Czech word for word, because it is the evidence of what was decided in advance.

- **Question.** Does the list with the sitting mayor get number 1 more often than chance would give, when the order is drawn by the office of the same municipality or city district?
- **Measure.** The number of first places of the mayor’s list, without two municipalities known beforehand, against the exact distribution of chance (probability 1/k in each draw, k being the number of lists). One-sided test, 5% level.
- **Conclusion.** p ≤ 0.05: first places do not match chance, with an independent recalculation required before publication. p > 0.05: we did not find an excess, which does not mean the draws were random; the 95% upper bound is stated.
- **Second step.** Only if the main calculation gave p ≤ 0.05 were municipalities to be asked how they had held the draw. It did not, so the step was not taken.
- **Safeguards.** One run with locked code and data. Only summaries are published, with no towns or people named as suspicious.

## What is in the folder

| File | Contents |
|---|---|
| `PLAN.md` | the final plan |
| `kod/hlavni.py`, `kod/starosta.py`, `kod/spolecne.py` | main calculation and identification of the sitting mayor |
| `kod/01` to `kod/13` | download of the registers and pilot of the data |
| `vysledky/hlavni_vysledek.json` | result of the only full run |
| `vysledky/zamek_hlavni.json` | fingerprints of the data and the original programs before the run |
| other `vysledky/*.json` | pilot: counts, simulations, comparison with the records of the draws |

**When the plan was written:** 24 December 2026 16:04; fourth and final version 17:36, calculation 17:44. `PLAN.md` is the final version and describes the changes from the earlier ones at the end. The line “Stav” (status) was added after the result. The times come from the original private repository. This public history is younger and does not prove them on its own.

### Czech names

Programs and result files keep their Czech names. The main ones:

`hlavni` main, `starosta` mayor, `spolecne` shared functions, `stahni` download, `vyber_mest` selection of towns, `pouzitelna` usable draws, `protokoly` records of draws, `simulace` simulations, `uplnost` completeness, `zamek` lock.

Fields in `vysledky/hlavni_vysledek.json`: `losovani` draws, `pozorovano` observed, `ocekavano` expected, `horni_mez_95` 95% upper bound, `odhad_podilu` estimated share, `nalez` finding, `zaver` conclusion, `vedlejsi` secondary calculations, `starosta_na_cisle_2` mayor at number 2, `po_volbach` election by election.

## Data

| Source | Licence and terms |
|---|---|
| [Election registers and code lists of the Czech Statistical Office](https://www.volby.cz/opendata/opendata.htm), 2006–2026 | Czech Statistical Office, CC BY 4.0 |

Downloaded: 24 December 2026. The data are not distributed here and the licence of this repository does not apply to them.

## How to run the calculation

Run the commands from this folder. You need [uv](https://docs.astral.sh/uv/).

```sh
bash kod/01_stahni.sh
uv run --project kod kod/hlavni.py --test
```

The full run will not start a second time, because the result already exists. To repeat it, delete `vysledky/hlavni_vysledek.json` and `vysledky/zamek_hlavni.json`, run `kod/hlavni.py --zamek`, commit the new lock to git and then run `kod/hlavni.py --ostry`.

## What is missing and what cannot be repeated

- **We do not publish the names of the two municipalities known beforehand**, and the main calculation leaves them out. Without the names the program counts 3,198 draws and 567 number ones (p = 0.13), which is a secondary calculation also found in `hlavni_vysledek.json`. With the names in the file `data/zname_obce.json` it gives the published 562 out of 3,191.
- Five programs (`02`, `03`, `07`, `12` and `hlavni.py`) therefore differ in a few lines from those that ran. Of these, only `hlavni.py` is in the lock, so its fingerprint does not match. Program 07 reads the serial numbers for the second round of searching from `data/nejiste.txt`, which is not included (numbers on one line, separated by a space).
- **The check** of 100 mayors and of the records of draws from 50 towns was done by an AI model: the tables contain names of people and municipalities, so only the totals are published. Programs 04 and 07 called a search engine whose results change.

## Who prepared and checked it

- **Preparation:** AI models prepared the calculations, the checks and the text to the author’s brief.
- **Independent recalculation:** A second program did not recalculate the result; the plan required that only for a finding. The code passed a trial with random numbers.
- **Critic:** Verdict before the run: run after changes. The four necessary changes are in the plan.
- **What a human verified:** So far we have no record of a human having personally verified anything in this study.
