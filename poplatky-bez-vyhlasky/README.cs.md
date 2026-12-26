# Vybírají obce poplatky, ke kterým jim zanikla vyhláška?

English: [README.md](README.md)

Studie na webu: [vyzkum.kobliha.dev/studie/poplatky-bez-vyhlasky/](https://vyzkum.kobliha.dev/studie/poplatky-bez-vyhlasky/) · zastaveno, uzavřeno 25. 12. 2026

## Výsledek

Stejně jako na webu:

> Nevíme. Na webech obcí dnes většinou nejde poznat, co vybíraly loni. Rozhodnout jsme uměli u pěti obcí ze třiceti.

| Potřeba | Vyšlo | Rozdíl |
|---|---|---|
| aspoň 10 rozhodnutých obcí z 30 | 5 obcí | chybělo pět obcí |

U každé z 30 vylosovaných obcí jsme hledali na jejím webu, jestli poplatek v roce 2025 vybírala. Rozhodnout to šlo u 5. Při 9 a méně měla studie skončit.

### Pravidla napsaná předem

| Pravidlo | Vyšlo | Verdikt |
|---|---|---|
| Rozhodnout jde aspoň u 10 obcí z 30 | 5 | neprošlo |
| Program se splete nejvýš u 2 obcí z 20 | 0 | prošlo |
| Web chybí nebo zakazuje čtení nejvýš u 11 obcí | 1 | prošlo |
| Licence dovolí zveřejnit součty | dovolí | prošlo |

### Co z toho neplyne

- Že obce vybírají poplatky neoprávněně. Ani že nevybírají.
- Že obec bez záznamu v souboru vyhlášku nemá. Jedna ze 30 ji ve skutečnosti měla.
- Nic o konkrétní obci a nic o tom, jestli by se peníze musely vracet.

### Omezení

- Pět ze 30 znamená 17 %, s intervalem od 6 do 35 %. Ani horní mez nesahá k polovině.
- Vyhláška se dá přehlédnout, třeba když ji vydala obec, která se mezitím sloučila s jinou.
- Všechno čtení dělal model AI. Člověk obce zatím nekontroloval.

## Co je ve složce

| Soubor | Obsah |
|---|---|
| `PLAN.md` | plán zkoušky; dva oddíly o dopisech obcím a o kontrole člověkem, která neproběhla, jsou vypuštěné |
| `kod/vzorek.py`, `kod/sbirka.py`, `kod/weby.py`, `kod/skeny.py`, `kod/archiv.py` | losování, Sbírka předpisů, weby obcí, skeny a archiv |
| `kod/doklady.py`, `kod/souhrn.py` | podklady, které pak četl model AI, a součty |
| `kod/pravidla.py` | jak často by pravidla zastavila dobrou studii náhodou |

**Kdy vznikl plán:** 25. 12. 2026 10:47, zkouška skončila týž den. Časy jsou z původního soukromého úložiště. Tahle veřejná historie je mladší a sama to nedokazuje.

## Data

| Zdroj | Licence a podmínky |
|---|---|
| [Monitor Státní pokladny](https://monitor.statnipokladna.gov.cz/datovy-katalog/licence) | Ministerstvo financí, podmínky v odkazu |
| [Soubor obecně závazných vyhlášek](https://obecnivyhlasky.cz/data) | CC BY 4.0 |
| [Sbírka právních předpisů územních samosprávných celků](https://sbirkapp.gov.cz) | licence neuvedena |

Staženo: 25. 12. 2026. Data se tu nešíří a licence tohoto úložiště pro ně neplatí.

## Jak výpočet spustit

Příkazy se spouštějí z této složky. Potřeba je [uv](https://docs.astral.sh/uv/).

```sh
python kod/pravidla.py   # pravděpodobnosti pravidel, data nepotřebuje
```

Pořadí ostatních programů: `vzorek.py`, `sbirka.py`, `weby.py`, `skeny.py`, `archiv.py`, `doklady.py`, `souhrn.py`. Vstupní soubory Monitoru a vyhlášek se stahují ručně do `data/`.

## Co chybí a co se nedá zopakovat

- **Seznam obcí, uložené stránky a zařazení jednotlivých obcí (dělal ho model AI)** nezveřejňujeme, týkají se konkrétních obcí. Bez zařazení `souhrn.py` neběží, čísla 5 a 14 ze 30 tedy odsud ověřit nejdou.
- Weby obcí se mění, dnešní čtení by dopadlo jinak.
- Kolik z rozhodnutých obcí poplatek bez vyhlášky vybíralo, neříkáme ani tady.

## Kdo to připravil a zkontroloval

- **Příprava:** Výpočty, kontroly i text připravily modely AI podle zadání autora.
- **Nezávislý přepočet:** Žádný. Studie skončila před hlavním výpočtem.
- **Oponent:** Návrh dostal posudek před zkouškou, ve složce studie ale samostatně uložený není.
- **Co ověřil člověk:** Zatím nemáme zapsáno, že by něco z této studie ověřil člověk vlastníma rukama.
