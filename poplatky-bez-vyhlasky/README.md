# Do Czech municipalities collect fees whose bylaw has lapsed?

Česky: [README.cs.md](README.cs.md)

Study on the website: [vyzkum.kobliha.dev/en/studies/fees-without-a-bylaw/](https://vyzkum.kobliha.dev/en/studies/fees-without-a-bylaw/) · stopped, closed 25 December 2026

## Result

As on the website:

> We don’t know. Today’s municipal websites mostly do not show what a municipality collected last year. We could decide for five municipalities out of thirty.

| Needed | Result | Gap |
|---|---|---|
| at least 10 municipalities decided out of 30 | 5 municipalities | five municipalities short |

For each of 30 randomly drawn municipalities we searched its website for whether it collected the fee in 2025. It could be decided for 5. At 9 or fewer the study was to end.

### Rules written in advance

| Rule | Result | Verdict |
|---|---|---|
| It can be decided for at least 10 municipalities out of 30 | 5 | failed |
| The program is wrong for at most 2 municipalities out of 20 | 0 | passed |
| Website missing or barring access for at most 11 municipalities | 1 | passed |
| The licence allows totals to be published | it does | passed |

### What does not follow from this

- That municipalities collect fees without authority. Nor that they do not.
- That a municipality without an entry in the file has no bylaw. One of the 30 did in fact have one.
- Anything about a particular municipality, or about whether the money would have to be returned.

### Limitations

- Five out of 30 is 17%, with an interval from 6 to 35%. Not even the upper limit reaches a half.
- A bylaw can be overlooked, for example when it was issued by a municipality that has since merged with another.
- All the reading was done by an AI model. No human has checked the municipalities yet.

## The plan in brief

This is a summary in English. The binding version is the Czech original, [PLAN.md](PLAN.md). It stays in Czech word for word, because it is the evidence of what was decided in advance.

- **Background.** A Czech municipality may introduce a fee for dogs or household waste only by a bylaw (*vyhláška*). Bylaws issued before 1 January 2022 had to be entered in a national collection within three years, otherwise they lapsed.
- **Question.** How many municipalities collected a fee for dogs or waste for the year 2025 although they had no valid bylaw for it?
- **Measure.** One case is a municipality and a fee. Both must hold: the municipality itself published a rate or a call for payment explicitly for 2025, and the collection holds no bylaw introducing the fee that was in force at any time in 2025. Disputed situations are counted separately.
- **Stopping rules.** Stop if 9 or fewer of 30 municipalities can be decided; if the program wrongly reports a missing bylaw for at least 3 of 20; if the website is missing or forbids access for at least 12 of 30; or if a licence does not allow totals to be published.
- **Rule.** The pilot reports only for how many municipalities the question can be decided, not how many of them are cases.

## What is in the folder

| File | Contents |
|---|---|
| `PLAN.md` | plan of the pilot; two sections, on letters to municipalities and on a check by a human that did not take place, are left out |
| `kod/vzorek.py`, `kod/sbirka.py`, `kod/weby.py`, `kod/skeny.py`, `kod/archiv.py` | random draw, the Collection of Legal Regulations, municipal websites, scans and archive |
| `kod/doklady.py`, `kod/souhrn.py` | material that an AI model then read, and totals |
| `kod/pravidla.py` | how often the rules would stop a good study by chance |

**When the plan was written:** 25 December 2026 10:47, the pilot ended the same day. The times come from the original private repository. This public history is younger and does not prove them on its own.

### Czech names

Programs and result files keep their Czech names. The main ones:

`vzorek` sample, `sbirka` the national collection of bylaws, `weby` websites, `skeny` scans, `archiv` archive, `doklady` evidence, `souhrn` summary, `pravidla` rules. In the plan, *psi* are dogs, *odpad* is waste and *obec* is a municipality.

There are no result files here.

## Data

| Source | Licence and terms |
|---|---|
| [State Treasury Monitor](https://monitor.statnipokladna.gov.cz/datovy-katalog/licence) | Czech Ministry of Finance, terms at the link |
| [File of generally binding municipal bylaws](https://obecnivyhlasky.cz/data) | CC BY 4.0 |
| [Collection of Legal Regulations of Local Authorities](https://sbirkapp.gov.cz) | no licence stated |

Downloaded: 25 December 2026. The data are not distributed here and the licence of this repository does not apply to them.

## How to run the calculation

Run the commands from this folder. You need [uv](https://docs.astral.sh/uv/).

```sh
python kod/pravidla.py   # probabilities of the rules, needs no data
```

Order of the other programs: `vzorek.py`, `sbirka.py`, `weby.py`, `skeny.py`, `archiv.py`, `doklady.py`, `souhrn.py`. The input files from the Monitor and the bylaw file are downloaded by hand to `data/`.

## What is missing and what cannot be repeated

- **We do not publish the list of municipalities, the saved pages or the classification of individual municipalities (done by an AI model)**, because they concern particular municipalities. Without the classification `souhrn.py` does not run, so the figures 5 and 14 out of 30 cannot be verified from here.
- Municipal websites change; reading them today would turn out differently.
- How many of the municipalities decided collected the fee without a bylaw is something we do not say here either.

## Who prepared and checked it

- **Preparation:** AI models prepared the calculations, the checks and the text to the author’s brief.
- **Independent recalculation:** None. The study ended before the main calculation.
- **Critic:** The proposal was assessed before the pilot, but the assessment is not saved separately in the study folder.
- **What a human verified:** So far we have no record of a human having personally verified anything in this study.
