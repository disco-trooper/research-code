# Nezávislý přepočet: čísla (25. 12. 2026)

Zapsáno před otevřením `vysledky/VYSLEDEK.md`, programů autorů i jejich mezivýsledků. Viděl jsem jen `PLAN.md`, `DATA.md` a zprávy commitů v `git log`.

Program: `prepocet.py` (vlastní, bez atlite). Vstupy jen ze surových souborů v `zkouska-mapa-lodi/mapa-lodi/data/`; `data/mezi` jsem nepoužil.

## Postup a zjednodušení

- Mřížka 200 m, EPSG:3035, hodnota ze středu čtverečku (nejbližší soused). Úplné sčítání, žádné losování.
- Moře: Marine Regions v12 LR, `200NM` a `Overlapping claim` (pro DNK a GRC je jen `200NM`), kusy pod 0,1 čtverečního stupně pryč.
- Ověřeno v `d2824381`: hloubka ac/dc do 60 m, float 60 až 1 000 m; ac do 30 km od břehu, dc nad 30 km; Natura vyloučit; `ship_threshold: 400`, tedy hodnota > 21 024 000; `excluder_resolution: 200`.
- EMODnet: průměr 2017 až 2020, rušné ≥ 3 h/km² za měsíc.
- **Lem** (hlavní čísla): jako atlite, pixel vstupu se středem mimo moře dostane náhradní hodnotu (lodě nevyloučí, Natura nevyloučí, hloubka −1 000 m). Vedle toho „bez lemu“.
- Nedělím moře na oblasti rozvoden a nedělám převod na mřížku počasí. Lem je proto jen po obvodu země.

## Hlavní čísla (s lemem, součet tří druhů)

| | Dánsko | Řecko |
|---|---:|---:|
| Moře celkem, km² | 104 265 | 483 105 |
| Posuzované moře bez lodní vrstvy (W), km² | 85 616 | 181 102 |
| Vyřazeno lodní vrstvou (A), km² | 53 063 | 99 146 |
| A / W | 61,98 % | 54,75 % |
| Pokrytí W EMODnetem | 100 % | 100 % |
| Rušné moře z W | 18,23 % | 9,69 % |
| H (vyřazeno z rušného) | 83,10 % | 80,46 % |
| F (vyřazeno z klidného) | 57,27 % | 51,99 % |
| H − F, procentní body | 25,83 | 28,48 |

## Bez lemu

| | Dánsko | Řecko |
|---|---:|---:|
| W, km² | 85 554 | 180 809 |
| A, km² | 53 182 | 99 189 |
| A / W | 62,16 % | 54,86 % |
| Rušné z W | 18,23 % | 9,70 % |
| H / F | 83,37 / 57,43 % | 80,66 / 52,09 % |
| H − F | 25,94 | 28,58 |

## Po druzích (s lemem)

| | W, km² | A, km² | A / W | rušné | H | F | H − F |
|---|---:|---:|---:|---:|---:|---:|---:|
| DK ac | 32 884 | 20 735 | 63,06 % | 35,03 % | 81,90 | 52,90 | 29,00 |
| DK dc | 40 088 | 24 352 | 60,75 % | 6,07 % | 84,42 | 59,22 | 25,21 |
| DK float | 12 644 | 7 976 | 63,08 % | 13,12 % | 89,51 | 59,09 | 30,42 |
| GR ac | 14 246 | 3 893 | 27,33 % | 24,39 % | 53,96 | 18,74 | 35,22 |
| GR dc | 3 821 | 1 063 | 27,81 % | 21,69 % | 52,16 | 21,06 | 31,10 |
| GR float | 163 035 | 94 191 | 57,77 % | 8,12 % | 89,19 | 55,00 | 34,19 |

Celkové W na vzdálenosti od břehu nezávisí: ac a dc se přesně doplňují. Břeh mění jen rozdělení mezi ně.
