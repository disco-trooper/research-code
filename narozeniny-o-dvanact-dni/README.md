# How many people in the catalogue have a birthday shifted by twelve days?

Česky: [README.cs.md](README.cs.md)

Study on the website: [vyzkum.kobliha.dev/en/studies/birthdays-twelve-days-off/](https://vyzkum.kobliha.dev/en/studies/birthdays-twelve-days-off/) · stopped, closed 24 December 2026

## Result

As on the website:

> We don’t know. There was no reliable list of correct dates against which the catalogue could be measured.

| Needed | Result | Gap |
|---|---|---|
| at least 300 usable people | about 28 | short by more than nine tenths |

For the share of errors to mean anything, we needed at least 300 people whose correct date we know for certain. According to the pilot there would be about 28 of them, 155 at best.

### Rules written in advance

The five most important of twelve. Of the others, three failed because there were too few cases, and two could not be judged.

| Rule | Result | Verdict |
|---|---|---|
| At least 300 usable people in the full run | about 28 | failed |
| A record in the catalogue for at least 95% | 300 of 300 | passed |
| Pairs of dates in the dictionary are consistent, at most 5% wrong | 4 of 12 do not fit | failed |
| For people from abroad, a shift in at most 2 cases | 3 of 25 | failed |
| Artificial data come out exactly | they did | passed |

### What does not follow from this

- That the catalogue has wrong dates. We did not calculate the main share.
- That the library or the authors of the dictionary made mistakes.
- Anything about particular people; we do not give their names.

### Limitations

- One additional total gave us an indirect hint of the direction of the result. We removed it from the code and the output, and we do not give the numbers. Any further study should be designed by someone else.
- The other database we compared with may not be independent. The second date in it may be calculated by a program.

## The plan in brief

This is a summary in English. The binding version is the Czech original, [PLAN.md](PLAN.md). It stays in Czech word for word, because it is the evidence of what was decided in advance.

- **Question.** For how many people from the Baltic region does the German national catalogue (GND) hold a date of birth in the old calendar without admitting it?
- **Measure.** H is the share of “silent” records (one date, no note on the calendar) in which the GND date equals the old-calendar date from the BBLD dictionary. 95% Wilson interval.
- **Conclusion.** Interval entirely above 5%: many. Entirely below 5%: few, the data can be used with that caveat. Otherwise: undecided.
- **Limits for the pilot.** Twelve rules, P1 to P12. Among others: at least 300 silent records expected in the full run, a GND record obtained for at least 95% of people, the shift not matching the century for at most 5% of pairs in the dictionary (with at least 40 pairs), and at most 2 of 30 people for whom the dictionary and the EEVA database disagree by 10 to 13 days.
- **Rule.** Continue only if all are met. For the main group the pilot never says whether a date is old or new.

## What is in the folder

| File | Contents |
|---|---|
| `PLAN.md` | plan of the pilot |
| `kod/` | selection of people, reading of the dictionary and the catalogue, pilot; `hlavni.py` never ran |
| `kod/test_umela.py` | test on artificial records |
| `vysledky/zkouska.json` | totals of the pilot |

**When the plan was written:** 24 December 2026 22:57, the pilot ended the same evening. The times come from the original private repository. This public history is younger and does not prove them on its own.

### Czech names

Programs and result files keep their Czech names. The main ones:

`seznam` list, `vedlejsi_seznamy` secondary lists, `stahni_zkousku` download for the pilot, `zkouska` pilot, `tisk` print edition, `datumy` dates, `jadro` core, `hlavni` main, `test_umela` test on artificial data.

Fields in `vysledky/zkouska.json`: `dvojice` pair of dates, `neoznačené` unmarked, `tiché` silent, `přiznané` admitted, `falešný posun` false shift, `jedno z obou` one of the two dates, `sedí` and `nesedí` fits and does not fit, `staré` and `nové` old and new calendar.

## Data

| Source | Licence and terms |
|---|---|
| [BBLD](https://bbld.de), biographical dictionary of the Baltic region | states no licence, we do not distribute the content |
| [GND](https://wiki.dnb.de/download/attachments/50759357/548.pdf), German National Library | CC0 |
| [EEVA](https://utlib.ut.ee/eeva) | we found no licence, we do not distribute the content |
| Wikidata | CC0 |

Downloaded: 24 December 2026. The data are not distributed here and the licence of this repository does not apply to them.

## How to run the calculation

Run the commands from this folder. You need [uv](https://docs.astral.sh/uv/).

```sh
cd kod
python test_umela.py                   # artificial data, seconds
python 01_seznam.py && python 03_vedlejsi_seznamy.py && python 04_stahni_zkousku.py
python 05_zkouska.py
```

The downloading has pauses and takes hours. Please do not shorten them.

## What is missing and what cannot be repeated

- Neither the downloaded pages nor the list of people are included.
- One additional total that hinted at the direction of the result was removed from the code and the output before publication.
- The estimate of about 28 usable people is our own arithmetic: 1 person out of 300 in the pilot, scaled to the whole list.

## Who prepared and checked it

- **Preparation:** AI models prepared the calculations, the checks and the text to the author’s brief.
- **Independent recalculation:** None. The study ended before the main calculation.
- **Critic:** The proposal was assessed before the pilot, but the assessment is not saved separately in the study folder.
- **What a human verified:** So far we have no record of a human having verified anything in this study with their own hands.
