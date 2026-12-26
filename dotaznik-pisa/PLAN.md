# Měří dotazník PISA zčásti právě dopsaný test? Plán zkoušky (návrh, 24. 12. 2026)

**Stav: ukončeno 24. 12. 2026.** Zkouška neprošla v podmínce vnímané obtížnosti (0,038 místo 0,05 SD), viz `vysledky/ZKOUSKA.md`.

## Otázka
Odpovídají žáci, kterým los přidělil těžší čtení, na otázky o vlastních čtenářských schopnostech jinak než žáci s lehčím čtením?

- Ano: dotazníky po testu nesou stopu čerstvého zážitku a jejich uživatelé to mají opravovat.
- Ne: tahle obava je u PISA zanedbatelná.

Studie neměří trvalou změnu sebedůvěry.

## Data
PISA 2018, žákovský dotazník a kognitivní soubor, bez registrace; podmínky OECD ověřit. `RCORE_TEST`, `RCORE_PERF`, `RS1_TEST`, `RDESIGN` (čtvrtina žáků má prohozené bloky), `PISADIFF` (vnímaná obtížnost), `SCREADCOMP` (hlavní výsledek), `SCREADDIFF`.

## Zkouška
Všechny země, ale `SCREADCOMP` a `SCREADDIFF` zůstanou zakryté: smí se počítat jen jejich chybějící hodnoty a rozptyl.
1. Ověřit los 10/50/90 % zvlášť podle `RDESIGN` a vyrovnanost původu žáků.
2. Změřit rozdíl skutečné úspěšnosti a vnímané obtížnosti mezi větvemi.
3. Porovnat podíl chybějících dotazníků.
4. Spočítat chybu odhadu na náhodně přeházeném losu, zvlášť pro čtení v první a ve druhé hodině.
5. Najít vložený efekt 0,03 směrodatné odchylky (SD) v umělých datech.

## Kdy skončit
| Podmínka | Důsledek |
|---|---|
| Podíly losu se liší od pravidla o víc než 2 body nebo původ žáků o víc než 0,05 SD | stop |
| Rozdíl úspěšnosti pod 8 bodů za čtecí hodinu | stop |
| Vnímaná obtížnost se liší o méně než 0,05 SD | stop |
| Chybějící dotazníky se liší o víc než 1 bod | stop |
| Chyba odhadu nad 0,010 SD | stop |

## Hlavní výpočet (až po zkoušce)
Rozdíl `SCREADCOMP` mezi těžkou a lehkou první větví uvnitř země × úvodní části × výkonové skupiny. Oboustranný test 5 %. Pásmo zanedbatelnosti ±0,02 SD. Vedlejší: čtení v první proti druhé hodině. Potvrzení: TIMSS 2023, jen slabé.
