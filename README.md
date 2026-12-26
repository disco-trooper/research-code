# Code for the studies at vyzkum.kobliha.dev

Česky: [README.cs.md](README.cs.md)

Programs, analysis plans written in advance and small result files for the studies published at [vyzkum.kobliha.dev](https://vyzkum.kobliha.dev/en/). Each folder has the same name as the Czech address of its study.

## Studies

| Folder | Question | Status | What is here |
|---|---|---|---|
| [mapa-lodi](mapa-lodi/) | [How much sea does a faulty shipping map take away from wind turbines?](https://vyzkum.kobliha.dev/en/studies/ship-map/) | completed | plan, code, results |
| [stalinuv-kalendar](stalinuv-kalendar/) | [Did the weather follow Stalin’s six-day week?](https://vyzkum.kobliha.dev/en/studies/stalins-calendar/) | completed | plan, code, results |
| [losovani-voleb](losovani-voleb/) | [Does the mayor draw number one when their own office holds the draw?](https://vyzkum.kobliha.dev/en/studies/ballot-draw/) | completed | plan, code, results |
| [mapa-sucha](mapa-sucha/) | [Does it matter who happens to be drawing the drought map?](https://vyzkum.kobliha.dev/en/studies/drought-map/) | stopped | plan, code, results |
| [dotaznik-pisa](dotaznik-pisa/) | [Does the PISA questionnaire partly just capture pupils’ mood right after the test?](https://vyzkum.kobliha.dev/en/studies/pisa-questionnaire/) | stopped | plan, code, results |
| [mraky-nad-spalenisti](mraky-nad-spalenisti/) | [Does a large forest fire change the cloud cover over the burnt land for years?](https://vyzkum.kobliha.dev/en/studies/clouds-over-burn-scars/) | stopped | plan, code, results |
| [poradi-na-stk](poradi-na-stk/) | [At a roadworthiness test, does it matter which car went before yours?](https://vyzkum.kobliha.dev/en/studies/inspection-order/) | stopped | plan, code, results |
| [konec-skladky](konec-skladky/) | [Does a landfill close in the year its operator reported?](https://vyzkum.kobliha.dev/en/studies/landfill-closure/) | stopped | plan, code, results |
| [narozeniny-o-dvanact-dni](narozeniny-o-dvanact-dni/) | [How many people in the catalogue have a birthday shifted by twelve days?](https://vyzkum.kobliha.dev/en/studies/birthdays-twelve-days-off/) | stopped | plan, code, results |
| [vlaky-pod-hranici](vlaky-pod-hranici/) | [Do Belgian trains arrive suspiciously often just under the delay limit?](https://vyzkum.kobliha.dev/en/studies/trains-under-the-limit/) | stopped | plan only, no code was written |
| [prvni-predpovedi-pocasi](prvni-predpovedi-pocasi/) | [Could the first weather forecaster do better than “tomorrow, same as today”?](https://vyzkum.kobliha.dev/en/studies/first-weather-forecasts/) | stopped | plan, code, results |
| [meze-v-krajine](meze-v-krajine/) | [How many kilometres of grassy field boundaries have vanished from the Czech countryside?](https://vyzkum.kobliha.dev/en/studies/field-boundaries/) | stopped | plan, code, results |
| [poplatky-bez-vyhlasky](poplatky-bez-vyhlasky/) | [Do Czech municipalities collect fees whose bylaw has lapsed?](https://vyzkum.kobliha.dev/en/studies/fees-without-a-bylaw/) | stopped | plan, code |
| [stesti-losu](stesti-losu/) | [Does a lucky draw still show in a tennis career five years later?](https://vyzkum.kobliha.dev/en/studies/luck-of-the-draw/) | completed | plan, code |
| [zlevnovani](zlevnovani/) | [Do things that have been getting cheaper keep getting cheaper?](https://vyzkum.kobliha.dev/en/studies/falling-costs/) | completed | plan, code, results |
| [predpoved-na-zitrek](predpoved-na-zitrek/) | [Did rain forecasts improve before computers arrived?](https://vyzkum.kobliha.dev/en/studies/forecast-for-tomorrow/) | completed | plan, code, results |

Each folder has a README with the result, the data sources, instructions and a list of what is missing. Stopped studies are here too: nobody has calculated their main result.

The READMEs are in English. The plans, the code and its comments, and the names of files and columns stay in Czech. Each README summarises the plan and explains the main Czech names; the Czech plan is the binding one.

## Who did this

AI models prepared the calculations, the checks, the critiques and the texts. “We” means one person and these programs. A human chooses the questions, gives the go-ahead for runs and decides what gets published. For none of the studies do we have a record of a human having verified the calculation or the reading of the data. The studies have not been peer reviewed. How we work is described on [the website](https://vyzkum.kobliha.dev/en/how-we-work/).

## What to expect

- **The programs are the ones that produced the numbers on the website.** We changed only personal paths and things needed to run them. In the ballot draw study we also removed the names of two municipalities, as its README explains. Where a program is missing, the README of the study says so.
- **This is not a polished library.** Comments and names are in Czech, and the programs were written by an AI for a single use.
- **The plans are verbatim**, and every place left out or altered is marked in them. In them, “majitel” (owner) means the author of the website and “oponent” (critic) another AI model. They also refer to internal reports and assessments that are not here.
- **The history starts with publication.** We state when each plan was written according to the original private repository.
- **Folder names in comments** may be the original ones: `sucho-autori` is `mapa-sucha`, `pisa-pisemka` is `dotaznik-pisa`, `stk-poradi` is `poradi-na-stk`, `skladky` is `konec-skladky`, `narozeniny-12-dni` is `narozeniny-o-dvanact-dni`, `vlaky-hranice` is `vlaky-pod-hranici`, `prvni-predpovedi` is `prvni-predpovedi-pocasi`, `meze` is `meze-v-krajine`, `poplatky-obci` is `poplatky-bez-vyhlasky`, `predpoved-zitra` is `predpoved-na-zitrek`.
- **Downloaded data are not here.** The programs save them to the folder `data/`, which git leaves out.

## Licence

**MIT + No Capture (MITNC-1.1)**, the full text is in the file [LICENSE](LICENSE). The code is publicly available, but the licence is not OSI-approved. It excludes companies developing AI that meet the conditions in its section 2.

The licence applies to our own code, plans, texts and results in this repository. It does **not apply** to:

- source data of third parties, which have their own terms, given in the README of each study,
- `mraky-nad-spalenisti/vysledky/prelety.csv`: contains information licensed under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada),
- numerical results in `mapa-lodi/` (`vysledek*.json`, `kontrola_evropa.json`, `vysledky/`, `prepocet/**/*.md`, `oponent-vysledku/vypis-testu.txt`): calculated partly from boundaries © EuroGeographics, non-commercial use only,
- third-party code: three functions in `mapa-lodi/tvary.py` come from PyPSA-Eur and remain under the MIT licence ([text](mapa-lodi/LICENSES/PyPSA-Eur-MIT.txt)).

## Found a mistake?

Contact details are at [kobliha.dev](https://kobliha.dev). We will add the correction to the study, with the date.
