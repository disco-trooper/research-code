# Dojíždějí vlaky těsně pod hranicí zpoždění? Plán (verze 1, 24. 12. 2026)

Zapsáno a commitnuto před otevřením dat zkoušky. Předem jsem četl jen návrh, posudek, popis polí, licenční údaj v katalogu, velikosti souborů a úryvky z vyhledávače o belgických smlouvách. Čísla o datech níže pocházejí od autora návrhu a oponenta.

## Otázka
V Belgii je vlak nedochvilný od 6:00 minut zpoždění. Měří se jen v cílové stanici a v první stanici bruselského spojení sever–jih (Brussel-Noord nebo Brussel-Zuid). Je příjezdů těsně pod 6:00 víc, než odpovídá hladkému průběhu, a to jen tam, kde se měří?

Nula znamená: ukazatel se neohýbá na úrovni sekund. Neříká nic o rušení vlaků ani o rezervách v jízdním řádu.

## Data
- [Infrabel, měsíční soubory](https://opendata.infrabel.be/explore/dataset/stiptheid-gegevens-maandelijksebestanden/), leden 2014 – listopad 2026, v katalogu CC0. Zpoždění v sekundách, všechny zastávky osobních vlaků.
- Zkouška: nejdřív jeden měsíc na význam polí, pak celkem 12 měsíců, jeden náhodný z každého roku 2014–2025 (semínko 20261224). Měsíce zkoušky se z hlavního výpočtu nevyřazují, protože okolí 6:00 v nich zůstane zakryté.
- **Měřený příjezd (M):** vnitrostátní vlak v cíli nebo v první stanici spojení sever–jih na své trase.
- **Neměřený příjezd (N):** vnitrostátní vlak v **téže stanici**, kde právě nekončí a není to jeho první stanice spojení. Stanice bez obou druhů vypadnou.
- Jen příjezdy plánované na celou minutu. Mezinárodní vlaky ven (jiná pravidla). Místa a období s jiným měřením (111 bodů ve smlouvě Infrabelu) ven podle doloženého seznamu a data.

## Hlavní test: jediný
- Počty příjezdů po 5 sekundách v okně 5:00–7:00. Poissonův model zvlášť pro M a N: hladina, skok na 6:00 a vlastní sklon na každé straně. Tím se odečte sklon (výhrada oponenta).
- N se převáží na stejné zastoupení stanic jako M.
- **δ = skok(M) − skok(N)**, v logaritmu počtu; kladné = nadbytek pod hranicí. Přibližně procenta.
- Chyba: bootstrap po celých kalendářních týdnech (1 000 opakování). Oboustranný test 5 %.
- **Mez pro „žádný skok“: ±2 %**, 90% interval celý uvnitř (dva jednostranné testy po 5 %).

| Výsledek | Závěr |
|---|---|
| p ≤ 0,05 a 90% interval není celý uvnitř ±2 % | skok existuje |
| p ≤ 0,05 a 90% interval celý uvnitř ±2 % | skok existuje, ale je zanedbatelný |
| p > 0,05 a 90% interval celý uvnitř ±2 % | žádný skok |
| jinak | nerozhodnuto |

Vedlejší údaje, závěr nemění: skok(M) samotný; cíle a bruselské spojení zvlášť; roky; okno ±45 a ±90 s; vynechání ±5 s kolem hranice.

## Falešné testy
- **F1:** tentýž výpočet na hranicích 2, 3, 4, 8, 9 a 10 minut. Okna nezasahují do zakrytého pásma. Hranice 5 a 7 minut se spočtou až v ostrém běhu, jejich okna k 6:00 sahají.
- **F2:** náhodně přehozené označení M a N uvnitř stanice a dne, na povolených hranicích.
- Nákladní vlaky odpadají, v souborech nejsou.

## Nezávislé potvrzení
Finsko, [Digitraffic](https://www.digitraffic.fi/en/railway-traffic/) (CC BY 4.0): jiný systém, dálkové vlaky s hranicí 5 minut a příměstské se 3 minutami. Skok každé skupiny na vlastní hranici minus skok téže skupiny na hranici té druhé. Potvrzeno, když má společný odhad stejné znaménko a p ≤ 0,05. Ve zkoušce jen odhad síly z počtu vlaků. Když síla nestačí, belgický výsledek se označí jako nepotvrzený.

## Nejsilnější jiné vysvětlení
Rezerva před cílem a jiný průběh jízdy do konečné. Posouvají celé rozložení, ostrý zlom na 6:00 nevyrobí; proto místní skok s vlastním sklonem. Druhé: zvláštnost záznamu času na celých minutách. Tu odečte N ve stejné stanici a ukážou falešné hranice. Opačné riziko: Infrabel zveřejňuje dochvilnost se stejnou hranicí i po jednotlivých zastávkách, takže N nemusí být nedotčené a δ může být podhodnocené. Proto se uvede i skok(M). Pobídka je navíc slabá: podle novin jde o jeden z 12 ukazatelů smlouvy.

## Zakrytí
Načítací kód zahodí každý příjezd se zpožděním 300 až 419 s dřív, než cokoli spočítá, a vypíše nejvýš jejich celkový počet dohromady pro M i N. Ostrý běh vyžaduje výslovný přepínač a souhlas majitele. Případný únik se přizná.

## Pravidla pro zastavení (po commitu se nemění), od nejlevnějšího

| # | Podmínka pro POKRAČOVAT | Nesplněno |
|---|---|---|
| P1 | **Seznam měřených stanic s datem změny.** Z dokumentů Infrabelu, SNCB nebo státu jde každý příjezd od začátku zvoleného období určit jako M, nebo N. Konkrétně: (a) pravidlo je doložené na začátku i na konci období; (b) u každé známé změny sady měřených míst, i u 111 bodů, je doložené datum aspoň na měsíc a seznam míst. Chybí-li seznam, ale datum je známé, smí se období useknout před změnou. Musí zbýt aspoň 6 let | ZASTAVIT |
| P2 | Hranice má doložený dopad na peníze nebo hodnocení ve zvoleném období | ZASTAVIT |
| P3 | **Přesnost času.** Zpoždění = skutečný − plánovaný čas u aspoň 99,5 % řádků; sekundy skutečného příjezdu: nadbytek na celé minutě i na kterékoli jiné sekundě nejvýš 5 % všech časů, u M i N; ručně ověřeno 20 vlaků (cíl, první bruselská stanice, souvislost trasy) a aspoň 19 označeno správně | ZASTAVIT |
| P4 | Úplnost: v každém z 12 měsíců chybí skutečný příjezd nejvýš u 5 % plánovaných příjezdů M a rozdíl podílu proti N je nejvýš 3 body | ZASTAVIT |
| P5 | F1 na 12 měsících: společný test šesti hranic p ≥ 0,01 **a** průměr skoků v absolutní hodnotě do 2 %, nebo neprůkazný (p ≥ 0,05) | ZASTAVIT |
| P6 | Očekávaná chyba δ pro celé období nejvýš 0,68 % (pak „žádný skok“ vyjde při skutečné nule aspoň v 80 % případů). Kolísání falešných hranic nad náhodu se k ní připočte | ZASTAVIT |
| P7 | Umělá data: při vloženém skoku 0 i 5 % zkreslení do 0,3 % a 95% interval pokryje pravdu v 92–98 % z 500 pokusů | opravit kód jednou; pak ZASTAVIT |

Doklad „nenalezen“ znamená nesplněno. Po první nesplněné podmínce zkouška končí a data dalších kroků se nestahují. Není-li doloženo, jak čas příjezdu technicky vzniká, uvede se to jako slabina; rozhoduje P3.

## Jak často pravidlo zastaví dobrou studii náhodou
Spočteno předem na umělých číslech (oponentových 79 měřených příjezdů denně ve 40 s kolem hranice, N dvakrát víc):
- P5: společný test 1,0 %, oba díly dohromady **1,2 %**. Skutečnou vadu se směrodatnou odchylkou 2 % zachytí jen ve 33 % případů, 3 % v 68 %, 4 % v 87 %. Proto ji hlídá i P6.
- P7: asi 0,2 %. P1–P4 posuzují doklady a miliony řádků, náhoda je zanedbatelná; ruční vzorek z P3 při skutečné chybovosti 0,5 % spadne v 0,5 % případů.
- **Celkem asi 2 %.** P6 není nahodilé: závisí na počtu příjezdů, který teď neznám.
- Očekávaná chyba δ: 0,48 % za 12 let, 0,53 % za 10 let, tedy zachytitelný skok 1,3–1,5 % s 80% jistotou. Pro jeden rok 1,7 % a 4,7 %.
