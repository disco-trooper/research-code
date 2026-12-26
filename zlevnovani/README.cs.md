# Zlevňuje dál to, co zlevňovalo doteď?

English: [README.md](README.md)

Studie na webu: [vyzkum.kobliha.dev/studie/zlevnovani/](https://vyzkum.kobliha.dev/studie/zlevnovani/) · dopočítáno, uzavřeno 26. 12. 2026

## Výsledek

Stejně jako na webu:

> Věci, které v evropských obchodech zlevňovaly proti ostatním, měly sklon zlevňovat i v dalším zhruba desetiletí. Kolik náskoku si udržely, přesně nevíme: odhad je tři čtvrtiny, možné je cokoli od necelé poloviny po celý. U cen přímo od výrobců jsme trvání neprokázali. Elektroniku, energie a léky hlavní výpočet neobsahuje.

| Potřeba | Vyšlo | Rozdíl |
|---|---|---|
| celý interval nad 0,5 | 0,63, interval od 0,40 | chybělo 0,10 |

Číslo říká, jaká část náskoku vydržela: 1 je celý, 0 nic. Že vydrží většina, bychom napsali, jen kdyby byl celý interval nad polovinou. Obě sady cen dohromady daly 0,63 (0,40 až 0,86). Tečka je dolní konec intervalu.

### Co z toho neplyne

- Proč náskok trval. Země sdílejí trh, dovoz z Číny i drahou energii a náš test to neoddělí.
- Kdo má pravdu ve sporu o budoucí ceny techniky. Baterie ani soláry v datech nejsou.
- Že většina náskoku vydrží nebo zmizí, ani nic o jednotlivé věci, firmě nebo zemi.
- Nic o světě mimo Evropu.

### Omezení

- Obě sady cen se rozcházejí a hlavní číslo je jejich průměr. Tři čtvrtiny váhy mají ceny v obchodech.
- Nezávislých skupin zboží je jen 15.

## Co je ve složce

| Soubor | Obsah |
|---|---|
| `PLAN.md` | plán se dvěma dodatky |
| `kod/ostry.py`, `kod/jadro.py`, `kod/data.py` | ostrý běh |
| `kod/zkouska.py`, `kod/svety.py`, `kod/test_ostry.py` | zkouška, umělé světy a testy |
| `kod/cteni2.js`, `kod/porovnej.py` | druhé čtení dat z jiného rozhraní |
| `kod/prepocet.py` | nezávislý přepočet |
| `vysledky/ostry/` | výsledky ostrého běhu |
| `vysledky/zamek.json`, `otisky-po-oprave.txt` | otisky dat a programů před během |
| `vysledky/oponentura-*/` | programy a výpisy oponentů |

**Kdy vznikl plán:** 26. 12. 2026 1:56, dodatky 2:09 a 2:21, výpočet 2:21. Časy jsou z původního soukromého úložiště. Tahle veřejná historie je mladší a sama to nedokazuje.

## Data

| Zdroj | Licence a podmínky |
|---|---|
| [Eurostat, spotřebitelské ceny (prc_hicp_aind)](https://ec.europa.eu/eurostat/databrowser/view/prc_hicp_aind/default/table) a [ceny výrobců (sts_inppd_a)](https://ec.europa.eu/eurostat/databrowser/view/sts_inppd_a/default/table) | © Evropská unie, [užití s uvedením zdroje](https://ec.europa.eu/eurostat/web/main/help/copyright-notice). Data jsme upravili. Eurostat za úpravy ani za náš výklad neodpovídá. |
| Bank of Japan, ceny výrobců | jen kontrola; zdroj: Bank of Japan, komerční kopírování dat jen se souhlasem banky |
| Statistics Canada, tabulka 18-10-0266 | jen kontrola; Statistics Canada Open Licence. Adapted from Statistics Canada, Table 18-10-0266, 26. 12. 2026. This does not constitute an endorsement by Statistics Canada of this product. |
| Statistický úřad Švédska (SCB) | jen kontrola čtení; CC0 |

Staženo: 26. 12. 2026. Data se tu nešíří a licence tohoto úložiště pro ně neplatí.

## Jak výpočet spustit

Příkazy se spouštějí z této složky. Potřeba je [uv](https://docs.astral.sh/uv/).

```sh
K='uv run --no-project --with numpy --with pandas python'
$K kod/zkouska.py                # stáhne data a ověří je
$K kod/test_ostry.py
$K kod/ostry.py --schvaleno
$K kod/prepocet.py data
```

Hotové kroky v `vysledky/ostry/` program přeskočí. Kdo chce počítat znovu, složku smaže.

## Co chybí a co se nedá zopakovat

- Eurostat data průběžně opravuje. S novým stažením se program zastaví, protože otisky v `zamek.json` nesedí.
- Data se nešíří.

## Kdo to připravil a zkontroloval

- **Příprava:** Výpočty, kontroly i text připravily modely AI podle zadání autora.
- **Nezávislý přepočet:** Souhlasí. AI v samostatném běhu napsala program jen podle plánu a dostala stejné číslo, interval 0,41 až 0,85.
- **Oponent:** Také AI, v dalším samostatném běhu. Verdikt: obstojí po úpravě textu. Úvodní odpověď je věta z posudku.
- **Co ověřil člověk:** Zatím nemáme zapsáno, že by něco z této studie ověřil člověk vlastníma rukama.
