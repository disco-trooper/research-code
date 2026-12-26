# Je šťastný los na dráze tenisty znát i za pět let?

English: [README.md](README.md)

Studie na webu: [vyzkum.kobliha.dev/studie/stesti-losu/](https://vyzkum.kobliha.dev/studie/stesti-losu/) · dopočítáno, uzavřeno 26. 12. 2026

## Výsledek

Stejně jako na webu:

> Když los dá začínajícímu tenistovi lehčí soupeře, za pět let to na jeho šanci hrát ještě hlavní soutěž nějakého turnaje skoro není znát: u obvyklého losu jde nejspíš o méně než tři desetiny procentního bodu ze čtyřiceti. Malou výhodu tím nevylučujeme a nulu jsme nedokázali.

| Potřeba | Vyšlo | Rozdíl |
|---|---|---|
| účinek nad 2,5 bodu | +0,64 bodu | chybělo 1,86 |

Za velký účinek jsme předem označili 2,5 procentního bodu na jednu výhru, kterou by hráč čekal navíc díky losu. Vyšlo +0,64 a celý interval leží pod čárou. Na celou výhru je to přepočet, obvyklý los dal asi sedminu výhry.

### Co z toho neplyne

- Že štěstí nehraje roli. Trvalá výhoda kolem jednoho procentního bodu na výhru se s daty snáší dobře.
- Nic o účinku samotné výhry. Los mění i soupeře, od kterého se hráč může učit.
- Nic o konci kariéry, o jednotlivých hráčích ani o životě mimo tenis.

### Omezení

- Účinek jednoho bodu by studie nepoznala asi ve dvou třetinách případů.
- Mluvíme o startech, ne o průměrném hráči. Když oponent dal každému hráči stejnou váhu, vyšlo +1,54 (+0,26 až +2,78). Ten test ale účinek nadsazuje.
- Vypadlo 37 % turnajů, hlavně kvůli neúplným údajům o nasazení a pavouku. Pavouky s volnými losy program vyřadil také, plán to výslovně neříkal. Přepočet s nimi závěr nezměnil.
- Pátý rok není celý příběh. Průměr let 6 až 8 vyšel oponentovi +1,31 (+0,22 až +2,44). Je to dodatečný pohled, vznikl až po hlavním výsledku.
- Data jsou kopie. Původní úložiště zmizelo a shodu ověřit nejde. Autorem dat je Jeff Sackmann a jeho [licence CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) dovoluje jen nekomerční užití.

## Co je ve složce

| Soubor | Obsah |
|---|---|
| `PLAN.md` | plán se třemi dodatky |
| `kod/beh.py`, `kod/jadro.py`, `kod/data.py`, `kod/priprava.py` | ostrý běh |
| `kod/zkouska.py`, `kod/druhy.py`, `kod/test_studie.py` | zkouška, druhý program a zkoušky na umělých datech |
| `prepocet/` | nezávislý přepočet a rozbor rozdílu |
| `oponentura-vysledku/` | pět předem zapsaných testů oponenta a jejich program |
| `soucty.sha256` | otisky stažených souborů |

**Kdy vznikl plán:** 26. 12. 2026 1:51, dodatky 2:07 a 2:30, výpočet 2:31. Časy jsou z původního soukromého úložiště. Tahle veřejná historie je mladší a sama to nedokazuje.

## Data

| Zdroj | Licence a podmínky |
|---|---|
| [Jeff Sackmann: tennis_atp a tennis_wta](https://huggingface.co/datasets/Aneeshers/tennis-sackmann-archive), kopie ve verzi `8ac86f7c` | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), jen nekomerční užití |

Staženo: 26. 12. 2026. Data se tu nešíří a licence tohoto úložiště pro ně neplatí.

## Jak výpočet spustit

Příkazy se spouštějí z této složky. Potřeba je [uv](https://docs.astral.sh/uv/).

```sh
mkdir -p data/surova && sh kod/stahni.sh
git diff --exit-code soucty.sha256   # stejná data jako tehdy
kod/spust.sh testy                   # umělá data
kod/spust.sh beh.py --ostry
uv run --no-project --with polars --with numpy --with numba python prepocet/prepocet.py
uv run python oponentura-vysledku/testy.py data
```

Potřebuje asi 3,5 GB paměti a 2,5 GB na disku.

## Co chybí a co se nedá zopakovat

- **Výstupní soubory výpočtu** přiložené nejsou. Data mají licenci CC BY-NC-SA a nejsme si jistí, jestli by se nevztahovala i na odvozené tabulky. Souhrnná čísla jsou výše a na webu.
- Původní úložiště autora dat zmizelo, shodu kopie s originálem ověřit nejde.
- Licence tohoto úložiště neplatí pro data ani pro nic, co z nich programem vyrobíte.

## Kdo to připravil a zkontroloval

- **Příprava:** Výpočty, kontroly i text připravily modely AI podle zadání autora.
- **Nezávislý přepočet:** Souhlasí. AI v samostatném běhu napsala vlastní program jen podle plánu a dostala +0,53 (−0,78 až +1,82).
- **Oponent:** Také AI, v dalším samostatném běhu. Verdikt: obstojí po úpravě textu. Úvodní odpověď je věta z posudku.
- **Co ověřil člověk:** Zatím nemáme zapsáno, že by něco z této studie ověřil člověk vlastníma rukama.
