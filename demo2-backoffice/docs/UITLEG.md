# Uitleg: hoe werkt elk onderdeel?

Dit document legt demo 2 uit in gewone taal, zodat je bij elke vraag eerlijk kunt vertellen wat er gebeurt.

## 1. Het grote plaatje

Twee losse delen, net als bij demo 1:

1. **De pipeline** (map `pipeline/`, Python). Leest de documenten in `documenten/`, bepaalt per document wat het is, haalt de gegevens eruit, controleert ze en stelt een boekingsregel voor. Het resultaat zet ze in `index.html` en in `data/resultaten.json`. Dit draai je vooraf.
2. **De pagina** (`index.html`). Toont de documenten, de meldingen en de voorstellen, en houdt bij wat jij goedkeurt, corrigeert of afwijst. De pagina bedenkt zelf niets.

```
documenten/*.txt + stamdata/*.csv  ->  pipeline (Python)  ->  index.html (data zit erin)
```

Het verschil met demo 1: daar staat de data in een apart bestand. Hier zit ze in de pagina zelf. Daardoor werkt `index.html` ook als je alleen dat ene bestand opent, bijvoorbeeld in een voorbeeldvenster.

## 2. De pagina

**Documenten** (eerste tabblad). Links de lijst, rechts het gekozen document. De lijst staat standaard op "Meldingen eerst": open documenten met een conflict bovenaan, dan met ontbrekende gegevens, dan met een aandachtspunt, dan de rest. Je kunt zoeken en filteren op status en soort.

Bij een document zie je vier blokken:

- **Document zoals het binnenkwam**: de tekst, precies zoals in het bestand.
- **Herkend door de assistent**: het soort document en de gegevens die eruit zijn gehaald. "Niet gevonden" in rood betekent: stond er niet in, of de regels hebben het gemist. Een veld met een melding krijgt een lichtgele achtergrond.
- **Meldingen**: wat de assistent opvalt, in drie soorten:
  - *Conflict*: gegevens spreken elkaar tegen. Voorbeelden: het IBAN wijkt af van wat we van deze leverancier kennen; het bedrag verschilt van de inkooporder; de totalen tellen niet op; dezelfde factuur kwam al eerder binnen; de afspraak valt op een zondag.
  - *Ontbreekt*: een verplicht gegeven is niet gevonden, zoals een factuurnummer, een adres of de handtekening van de klant.
  - *Let op*: niet fout, wel het bekijken waard. Bijvoorbeeld 9% btw in plaats van 21%, of een leverancier die we nog niet kennen.
- **Voorgestelde boekingsregel**: invulvelden die je kunt aanpassen. Een aangepast veld krijgt een oranje rand en er staat "Gecorrigeerd door medewerker".

**Knoppen.**

- *Goedkeuren en boeken*: zet de status op goedgekeurd. Er wordt **niets geboekt**: er is geen koppeling met een pakket. De knop is geblokkeerd zolang:
  - het document een conflict of ontbrekend gegeven heeft en het vinkje "Ik heb de meldingen gecontroleerd" niet staat;
  - je een bedrag hebt getypt dat niet als 1234,56 is geschreven, of een datum die niet als dd-mm-jjjj is geschreven (rode rand);
  - het soort document niet is herkend en er dus geen boekingsregel is.
- *Afwijzen*: het voorstel wordt niet gebruikt. Denk aan een dubbele factuur of een factuur met een verdacht IBAN.
- *Voorstel herstellen*: zet de oorspronkelijke waarden terug.
- *Heropenen*: maakt een afgehandeld document weer open.

**Onthouden.** Je keuzes worden bewaard in het geheugen van je browser (`localStorage`). Er gaat niets naar een server. In sommige voorbeeldvensters mag dat niet; dan werkt alles wel, maar na verversen is je sessie weg.

**Dashboard.** Vier tegels:

- *Documenten afgehandeld*: goedgekeurd plus afgewezen.
- *Goedgekeurd zonder wijziging*: van de afgehandelde documenten, het deel waar het voorstel ongewijzigd is goedgekeurd.
- *Afwijkingen gesignaleerd*: het aantal conflicten en ontbrekende gegevens dat de assistent heeft gemeld, en hoeveel daarvan in documenten zitten die al zijn afgehandeld. Een melding is een signaal; of het echt een fout was, beslist de medewerker.
- *Geschatte tijdwinst*: een rekensom, zie hieronder.

Daaronder grafieken met het aantal documenten per soort, het aantal meldingen per soort, en wat er met de voorstellen is gebeurd.

**De rekensom voor tijdwinst.** Drie getallen die je zelf kunt aanpassen: zelf overtypen en controleren (5 minuten), een voorstel controleren (1,5 minuut), extra bij corrigeren (2 minuten). Ongewijzigd goedgekeurd levert 5 − 1,5 = 3,5 minuut op, gecorrigeerd 5 − 1,5 − 2 = 1,5 minuut. Afgewezen en open documenten tellen niet mee. **Dit is een aanname, geen meting.**

**Export.** "Goedgekeurde regels exporteren (CSV)" maakt een bestand met één regel per goedgekeurd document, met de gecorrigeerde waarden. Puntkomma's als scheidingsteken, zodat het opent in een Nederlandse Excel. Dit is de stap die in het echt naar het boekhoudpakket zou gaan. De laatste kolommen zijn een spoor voor controle achteraf: welke meldingen het document had, of de medewerker het vinkje heeft gezet, en hoe laat het is goedgekeurd.

**Over deze demo.** Wat echt is en wat is nagespeeld, plus de tabel "Hoe vaak klopt de assistent?".

**Zelftest.** `index.html?zelftest=1` speelt een reeks handelingen na en toont onderaan of alles klopte. Het raakt je opgeslagen demo niet aan.

## 3. De bestanden

- `documenten/doc-01.txt` t/m `doc-25.txt`: de binnengekomen documenten. In 16 ervan zit bewust een fout of ontbrekend gegeven.
- `stamdata/leveranciers.csv`: de leveranciers die we kennen, met hun IBAN, de grootboekrekening waarop hun facturen horen en of er een inkooporder bij moet.
- `stamdata/inkooporders.csv`: inkooporders met het afgesproken bedrag.
- `data/handlabels.csv`: per document het soort en de fouten die erin zitten. Het antwoordenblad.
- `controle/`: acht extra documenten met hun labels, geschreven toen de regels al af waren. Ze staan niet in de demo; ze dienen alleen om de regels eerlijk te toetsen.

## 4. De pipeline

Je start hem in de map `demo2-backoffice` met `py -m pipeline`. Per document gebeuren vier dingen.

**Stap 1: soort bepalen** (`parsing.py`). Trefwoorden met een gewicht. "Factuurnummer" en "IBAN" wijzen op een inkoopfactuur, "Orderformulier" en "Akkoord klant" op een orderformulier, "Gewenste datum" en "Dagdeel" op een afspraakverzoek. Het soort met de hoogste score wint. Geen enkel trefwoord: "onbekend document".

**Stap 2: gegevens eruit halen** (`parsing.py`). Met vaste patronen: de waarde achter "Factuurdatum:", bedragen als "€ 1.250,00", nummers als `PO-2611` of `ZK-42110`, een IBAN, datums als "12-11-2026" of "27 november". Bij de bedragen kijkt de pipeline naar woorden op dezelfde regel: "subtotaal" of "excl" is het bedrag zonder btw, "btw" is het btw-bedrag, "totaal" of "te betalen" is het totaal.

**Stap 3: controleren** (`checks.py`). Gewoon rekenen en opzoeken:

- staan alle verplichte gegevens erin?
- is bedrag zonder btw plus btw gelijk aan het totaal (met 2 cent marge)?
- past het btw-bedrag bij 21% of 9%?
- tellen de regels op tot het subtotaal?
- kennen we de leverancier, en klopt het IBAN met wat we kennen?
- bestaat de inkooporder, en klopt het bedrag ermee?
- is hetzelfde factuurnummer van dezelfde leverancier al eerder binnengekomen?
- ligt de uitvoerdatum na de orderdatum, ligt de gewenste afspraak niet in het verleden of op zondag?

**Stap 4: boekingsregel voorstellen** (`booking.py`). Een inkoopfactuur wordt een inkoopboeking op de grootboekrekening uit de stamgegevens, tegen 1600 Crediteuren. Een orderformulier wordt een verkooporderregel. Een afspraakverzoek wordt een regel voor de planning met tijdvak en geschatte duur. Het rekeningschema is een voorbeeld.

Belangrijk om eerlijk te kunnen zeggen: **stap 1 en 2 zijn vaste regels, geen kunstmatige intelligentie.** Ze werken op deze documenten omdat ze daarop zijn afgesteld. **Stap 3 en 4 zijn gewone controles en zouden ook met een AI-model in stap 1 en 2 precies zo werken.** Juist dat is de bedoeling: het model leest, de eigen code rekent en vergelijkt.

**Controleren** (`evaluate.py`). `py -m pipeline --evaluate` vergelijkt de uitkomst met de handlabels, voor de demoset en de controleset:

- demoset: soort 25 van 25 goed, alle 16 fouten gevonden, geen vals alarm. Geflatteerd, want afgesteld;
- controleset: soort 6 van 8 goed, alle 3 fouten gevonden, maar 5 keer vals alarm. Een orderbevestiging en een afspraakverzoek als gewone e-mail werden niet herkend, en bedragen als "€ 105,-" of een label zonder dubbele punt werden gemist.

Dat verschil is de les: vaste regels lezen alleen de opmaak die ze kennen. Een AI-model heeft daar minder last van. Maar ook dat moet je meten voordat je het gelooft.

## 5. Live-modus (`live.py`)

Met `py -m pipeline --live` en een ingestelde `ANTHROPIC_API_KEY` stuurt de pipeline elk document naar de Claude API. Het model geeft het soort en de gegevens terug; de pipeline doet daarna dezelfde controles en maakt dezelfde boekingsregel. Is het antwoord onbruikbaar, dan worden voor dat document de vaste regels gebruikt.

Wat je eerlijk moet zeggen:

- deze stand is **niet uitgeprobeerd met de echte API**;
- de documenten gaan dan naar de servers van Anthropic, dus voor echte documenten heb je toestemming en afspraken nodig;
- het kost geld per document.

## 6. De tests

```powershell
py -m unittest discover -s pipeline/tests -t .
```

`pipeline/tests/test_pipeline.py` controleert onder meer: het herkennen van soorten, bedragen en datums; elke controle met een eigen voorbeeld; de boekingsregels; het in de pagina zetten van de data; dat er zonder sleutel of zonder `--live` nooit verbinding wordt gemaakt; dat de pagina precies de uitvoer van de pipeline bevat; en de live-modus met een **nagemaakt** antwoord. Alles werkt zonder API-sleutel en zonder internet.

## 7. Vragen die je kunt krijgen

**"Is dit AI?"** In deze demo niet: het lezen gebeurt met vaste regels, het controleren met gewone rekenregels. De pipeline heeft een stand waarin een AI-model het lezen doet; die is gebouwd maar nog niet met de echte dienst getest.

**"Boekt dit echt in mijn pakket?"** Nee. Boeken is gesimuleerd. Je kunt de goedgekeurde regels exporteren als CSV; veel pakketten kunnen zo'n bestand inlezen, maar dat is niet uitgeprobeerd.

**"Kan het mijn pdf's lezen?"** Niet in deze demo. Die werkt met tekstbestanden.

**"Hoe vaak zit het fout?"** Op de eigen documenten bijna nooit, maar daar is het op afgesteld. Op acht nieuwe documenten herkende het 6 van de 8 goed en gaf het 5 onterechte meldingen; de 3 echte fouten vond het wel. Hoe het bij jouw post werkt, meet je in een pilot.

**"Wat als de assistent een fout mist?"** Daarom keurt een mens elk document goed. De assistent maakt de controle sneller, niet overbodig.

**"Hoeveel tijd scheelt het?"** Dat weet niemand vooraf. Het dashboard rekent met een aanname die je zelf instelt.
