# At a roadworthiness test, does it matter which car went before yours?

Česky: [README.cs.md](README.cs.md)

Study on the website: [vyzkum.kobliha.dev/en/studies/inspection-order/](https://vyzkum.kobliha.dev/en/studies/inspection-order/) · stopped, closed 24 December 2026

## Result

As on the website:

> We don’t know. We could not verify reliably enough in what order the cars went.

| Needed | Result | Gap |
|---|---|---|
| at least 90% of pairs in the same order | 86.5% | short by 3.5 points |

The whole question depends on which car went before which. So we checked the order against the time of the emissions measurement. At least 90% of pairs were supposed to agree; 86.5% did.

### Rules written in advance

The five most important of eight. The remaining three passed, two of them narrowly or with a reservation.

| Rule | Result | Verdict |
|---|---|---|
| Time missing for at most 5% of records | 1.0% | passed |
| Order according to emissions agrees for at least 90% of pairs | 86.5% | failed |
| The inspector’s number is stable, at least 80% return the next year | 96–98% | passed |
| A car from the future has no effect (p at least 0.05) | p = 0.021 | failed |
| An inserted effect of 2 points is found | in 100% of trials | passed |

### What does not follow from this

- That the car ahead of you does not matter, or that it does.
- That inspectors do a bad job. We measured nothing of the kind, and we do not assess individual inspectors or stations.
- That cars have been in better condition since 2024.

### Limitations

- Only 5.4% of the roadworthiness inspections have the emissions measurement in the same report, so the yardstick rests on a small piece of the data.
- The test with the future car is weak; its error is 0.77 points.

## The plan in brief

This is a summary in English. The binding version is the Czech original, [PLAN.md](PLAN.md). It stays in Czech word for word, because it is the evidence of what was decided in advance.

- **Question.** Does an inspector find a defect more or less often when the previous car they inspected themselves had a defect, and is this effect different from the “effect” of a car that a colleague at the same station finished just before?
- **Measure.** δ is the effect of the inspector’s own previous car minus the effect of the colleague’s previous car, in percentage points. The predecessor’s actual result is replaced by a risk set in advance from the car’s age, mileage and fuel. Two-sided 5% test; the smallest effect of interest is ±0.5 points.
- **Conclusion.** p ≤ 0.05 and the 90% interval not entirely within ±0.5: the previous car changes the finding. p ≤ 0.05 and entirely within: an effect exists but is negligible. p > 0.05 and entirely within: the effect is negligible. Otherwise: inconclusive.
- **Limits for the pilot.** Eight conditions, P1 to P8. Among others: key fields missing for at most 5% of records, order according to the emissions measurement agreeing for at least 90% of neighbouring pairs, at least 80% of inspector numbers returning the next year, expected error of δ at most 0.17 points, and a test with the *next* car giving p ≥ 0.05 (0.01 to 0.05 means rework, below 0.01 stop).
- **Rule.** Continue only if all are met; the worst result decides. The pilot never links the assessed car’s defects with the car before it.

## What is in the folder

| File | Contents |
|---|---|
| `PLAN.md` | plan of the pilot |
| `kod/vyber_dnu.py`, `kod/nacti.py` | random draw of days, and loading with VINs, inspectors and stations hidden immediately |
| `kod/zkouska.py`, `kod/spolecne.py` | pilot |
| `kod/hlavni.py` | main calculation, ran only on artificial data |
| `vysledky/zkouska.json` | nationwide totals of the pilot |

**When the plan was written:** 24 December 2026 20:04, the pilot ended the same evening. The times come from the original private repository. This public history is younger and does not prove them on its own.

### Czech names

Programs and result files keep their Czech names. The main ones:

`vyber_dnu` selection of days, `nacti` load, `spolecne` shared functions, `zkouska` pilot, `hlavni` main; the option `--umela` means artificial data.

Fields in `vysledky/zkouska.json`: `chybi` missing, `cas` time, `technik` inspector, `stanice` station, `nájezd` mileage, `palivo` fuel, `pořadí souhlasí %` order agrees, `překryv` overlap, `závadou` with a defect.

## Data

| Source | Licence and terms |
|---|---|
| [Inspections of vehicles at STK (roadworthiness) and SME (emissions) stations](https://istp.data.md.gov.cz/api/lkod) | Czech Ministry of Transport, open data with no restrictions on use |

Downloaded: 24 December 2026. The data are not distributed here and the licence of this repository does not apply to them.

## How to run the calculation

Run the commands from this folder. You need [uv](https://docs.astral.sh/uv/).

```sh
K='uv run --no-project --with numpy --with pandas --with scipy --with scikit-learn --with pyarrow python'
$K kod/vyber_dnu.py && $K kod/nacti.py && $K kod/zkouska.py
$K kod/hlavni.py --umela
```

## What is missing and what cannot be repeated

- We do not distribute the inspection records, not even masked ones.
- Substitute numbers for inspectors and stations are generated anew at each loading, so the randomly drawn parts of the pilot may differ in the last digits.
- Nobody has calculated the main result.

## Who prepared and checked it

- **Preparation:** AI models prepared the calculations, the checks and the text to the author’s brief.
- **Independent recalculation:** None. The study ended before the main calculation.
- **Critic:** The proposal was assessed before the pilot, but the assessment is not saved separately in the study folder.
- **What a human verified:** So far we have no record of a human having personally verified anything in this study.
