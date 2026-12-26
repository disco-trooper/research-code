# Byl první předpovídač počasí tak špatný? Plán, verze 3 (25. 12. 2026)

Zapsáno a commitnuto před úpravou kódu, po [oponentuře](vysledky/OPONENTURA-PLANU.md) s verdiktem SPUSTIT PO OPRAVÁCH. Verze 1 je v commitu 930b5e5, verze 2 v 3692bcb; [druhá zkouška](vysledky/ZKOUSKA-2.md) splnila všech jedenáct mezí. **Žádná z nich se nemění.** Úspěšnost předpovědí dosud nikdo nepočítal.

## Otázka
Určil Robert FitzRoy **směr větru v 8 hodin příštího rána** lépe než jednoduché pravidlo? Hlavní test a tři soupeři zůstávají: setrvalost, obvyklý vítr pro měsíc a jejich kombinace, vždy se stejně širokou výsečí. **δ = podíl FitzRoye − podíl kombinace.**

Soupeř používá i vítr z pozdějších let. Nejde tedy o to, co měl FitzRoy ráno na stole, ale zda uměl víc než tabulka a dnešní vítr. Přesnější formulace, stejný test.

## Co se mění a proč

| Změna | Důvod |
|---|---|
| **Obvyklý vítr** se počítá z ranních měření stanic daného kraje ve **všech** dnech téhož měsíce jiných let. Pod 20 měření program skončí chybou | dělení krajů se čtyřikrát změnilo a program u části řádků tiše dosadil sever |
| **300 náhodných dvojic dnů** místo všech, 7–8 v každém ze 40 měsíců (leden 1862 až duben 1865). Předem i 150 záložních | stačí na rozdíl 3–5 bodů za zlomek práce. Jen pondělí až pátek, protože nedělní list většinou chybí |
| **Sporná pole ven.** Platí jen pole, kde A a B dají stejnou výseč. O sporu nerozhoduje stroj ani člověk | většina sporů je písmeno skryté ve hřbetu; rozhodování by otevřelo prostor k ovlivnění |
| **Barevně opravená pole ven** z hlavního testu; původní i opravené znění se spočte zvlášť | úpravy se podle FitzRoyovy knihy rozesílaly až odpoledne, u barevných tahů to ale není jisté |
| **Vlastní meze pro levý sloupec** (L1–L3) | stojí na něm hlavní test a shoda tam byla jen 83 % |
| Jeden převod jmen stanic, neznámé jméno je chyba. Kew patří k Jihovýchodu, Milford ke Středu, Jersey k pevnině | „Scarboro“, „Queenston“ a „Valencia“ by vypadly |
| Skript od přepisů k výpočtu, hotový před během | o sporech by se rozhodovalo až za běhu |
| Falešný test F2 vynechá z učení i rok, z něhož bere skutečnost; má mez | dosud nemohl selhat |
| Interval se rozšíří součinitelem **1,1** | při nulovém rozdílu hlásil kód rozdíl v 7,8 % pokusů místo 5 % |
| Umělá data mají skutečný kalendář, 300 dvojic a střídání krajů | proto zkouška chybu nenašla |

## Data a los
Dny losuje `kod/losovani.py` (semínko 20261225) do `losovani.csv`. Den D je pondělí až pátek; Velký pátek, 25. 12. a dny před nimi se nelosují. Chybí-li jeden z obou listů, bere se další náhradník téhož měsíce podle pořadí v souboru. Přepíší se předpovědi z vylosovaných dnů a **ranní měření ze všech listů**, protože na nich stojí obvyklý vítr. Nadpis levého sloupce musí jmenovat den D + 1, jinak pole vypadne. Neshodnou-li se přepisy na směru u stanice, měření chybí.

## Meze ostrého běhu
Vyhodnotí se před zobrazením δ. Nesplněno: **ZASTAVIT bez závěru.**

| # | Mez | Proč | Náhodné zastavení |
|---|---|---|---|
| L1 | A a B dají v levém sloupci stejný výsledek aspoň v **80 %** polí | zkouška měla 83 %; níž by přepisy byly horší, než jsme schválili | 3 %, je-li skutečnost 83 %; polovina, je-li 80 % |
| L2 | Po vyřazení sporných, opravených a nečitelných zbude aspoň **70 %** levých polí | mez P5; zkouška 74 % | 1 %, je-li skutečnost 74 % |
| L3 | Člověk naslepo: nejvýš **5 chyb ve 100** polích, kde se A a B shodly | větší společná chyba by srazila jen FitzRoye | 2 % při skutečné chybovosti 2 %, 8 % při 3 % |
| L4 | P3 a P7 znovu: ranní směr 90 %, dvě stanice v 80 % krajů a dnů | meze zkoušky | asi 0 |
| L5 | F1, otočené směry: \|δ\| do 0,5 bodu | mez P8 | asi 0 |
| L6 | F2: přehozené předpovědi neporazí obvyklý vítr o víc než **2 body** | víc by znamenalo, že soupeř je počítán špatně; 2 body jsou pod polovinou pásma ±5 | spočte se na umělých datech |

P2 (90 % pro oba sloupce) byla mez zkoušky a splnila se. Ostrý běh ji nepoužije: spor teď pole vyřadí, místo aby do výpočtu vnesl chybu. To **není** změkčení P2, ale jiný způsob zacházení se sporem; hlídají ho L1 až L3.

**Velikost vzorku.** Po 300 dnech program ukáže jen chybu δ. Nad 1,7 bodu se přidá všech 150 záložních dnů, jednou a naposled.

## Závěr pro každý možný výsledek
Chyba po týdnech × 1,1. Průkazný = 95% interval neobsahuje nulu.

| Výsledek | Závěr |
|---|---|
| průkazný, δ > 0, 90% interval sahá přes 5 bodů | FitzRoy určil směr ranního větru **lépe** než jednoduché pravidlo |
| průkazný, δ > 0, celý 90% interval do 5 bodů | **o málo lépe** |
| průkazný, δ < 0, 90% interval sahá přes −5 bodů | **hůř** |
| průkazný, δ < 0, celý 90% interval do −5 bodů | **o málo hůř** |
| neprůkazný, celý 90% interval v ±5 bodech | **prakticky stejně** |
| neprůkazný, interval širší | **nerozhodnuto**: uvede se jen interval, ne „rozdíl nebyl nalezen“ |
| malý vzorek (i se záložními dny je chyba nad 1,7) | platí tytéž řádky, do závěru se připíše „malý vzorek“ a nejmenší rozdíl, který šel zachytit |

**Pojistky, v tomto pořadí:**
1. Opravená pole se započtou jednou v původním, jednou v opraveném znění. Vyjde-li v některé variantě jiný směr závěru (lépe / stejně či nerozhodnuto / hůř), platí **nerozhodnuto**.
2. **Tlaková kontrola:** směr větru spočtený z tlaku mezi stanicemi. Stejné znaménko a průkazné: „potvrzeno“. Neprůkazné: „nezávisle nepotvrzeno“. Opačné a průkazné: **nerozhodnuto**, závisí na přístroji.
3. Hned vedle závěru vždy stojí výsledek pro **směr při největší síle od minulé zprávy**, i když mu odporuje.

Vždy se uvede i úspěšnost setrvalosti s pevnou výsečí 135° na použitých a vyřazených polích, aby bylo vidět, zda nevypadly těžší dny.

## Nejsilnější jiná vysvětlení
**Neúspěch:** předpověď platí na celý den, měření je z 8 ráno. **Úspěch:** barevné opravy podle odpoledních zpráv, nebo jen obvyklé západní větry.

## Co závěr nesmí říct
Nic o bouřkových výstrahách, o celém dni, o dnech bez uvedeného směru, o užitečnosti ani o tom, zda komise rozhodla správně. O FitzRoyově smrti jen věcně a bez spojitosti s výsledkem. Srovnání úřadu (1864) a komise (1866, body 21–24) se cituje jako předchůdce.

## Co musí projít teď, na umělých datech
| # | Mez (beze změny) |
|---|---|
| P8 | F1 do 0,5 bodu. Nově i: nezávislý výpočet hrubou silou dá u všech řádků stejný obvyklý vítr; F2 u předpovídače, který píše jen obvyklý vítr, vyjde v ±1 bodu |
| P9 | nejmenší zachytitelný rozdíl do 6 bodů, s 300 dny a i při skoro stejném větru ve všech krajích |
| P10 | vloženo 0 a 8 bodů: zkreslení do 1 bodu, krytí 92–98 % z 500 pokusů |

Chybu kódu smím opravit jednou a přiznám ji. Padne-li mez i potom: **ZASTAVIT.**

## Kde s oponentem nesouhlasím
- **Tisk z ledna a února 1862 místo novin:** jako kontrola barevných oprav je lepší, ale kopie není po ruce. Není proto podmínkou běhu; dokud chybí, platí pojistka 1.
- **Neznámé jméno vždy zastaví program:** jen když je čitelné. Nečitelné jméno `[?]` znamená chybějící měření, nad 2 % řádků chyba.
- **Zbytek posudku přijímám.**

Ostrý běh vyžaduje souhlas majitele v `vysledky/SCHVALENO.txt`.

## Doplněk 3.1 (25. 12. 2026): jediná povolená oprava, zapsaná před jejím spuštěním
Na umělých datech prošly P9, P10 a z P8 otočené směry i výpočet hrubou silou. **Neprošla nová podmínka F2:** předpovídač, který zná dlouhodobě obvyklý vítr, porazil soupeře o 2,3 až 3,8 bodu místo nejvýš 1. Není to překlep v kódu. Soupeř se učí jen z jednoho až tří měsíců dat, zná tedy obvyklý vítr hůř než člověk s dlouhou zkušeností a hlavní test tím FitzRoyovi trochu nadržuje.

**Oprava:** obvyklý vítr se učí z téhož měsíce **a obou sousedních**, stejnou vahou. Okno se vynechává celé podle roku prostředního měsíce, takže dny vedle předpovídaného dne se do učení nedostanou. Soupeř zesílí, test bude vůči FitzRoyovi přísnější. Mez ±1 bod, L6 ani ostatní meze se nemění. Nevyjde-li podmínka ani teď, platí ZASTAVIT; další úprava nebude.
