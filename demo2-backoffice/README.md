# Backoffice-assistent (demo 2)

> **Over dit project**
> - **Fictief bedrijf en fictieve data.** Het bedrijf, de leveranciers, de klanten, de documenten, de bedragen en de rekeningnummers zijn allemaal verzonnen. Er zitten geen echte personen, bedrijven of klantgegevens in.
> - **Gebouwd met Claude Code.** De code en de documentatie zijn gemaakt met Claude Code, de programmeerassistent van Anthropic.
> - **AI-modus nog niet live getest.** De optionele live-modus, die de Claude API gebruikt, is nooit tegen de echte API gedraaid. De standaardstand gebruikt vaste regels en geen AI.

## Het probleem

Bij een klein bedrijf komen elke week inkoopfacturen, orderformulieren en afspraakverzoeken binnen. Iemand moet de gegevens overtypen, controleren of het rekeningnummer en de inkooporder kloppen en de boeking klaarzetten. Dat is handwerk, en een afwijkend rekeningnummer of een ontbrekend gegeven valt makkelijk niet op.

## Wat de demo doet

Een demo van een hulp voor de administratie van een klein bedrijf. De assistent leest binnengekomen documenten (inkoopfacturen, orderformulieren en afspraakverzoeken), haalt de gegevens eruit, signaleert ontbrekende en tegenstrijdige gegevens en zet een boekingsregel klaar. Een medewerker corrigeert, keurt goed of wijst af. Goedgekeurde regels exporteer je als CSV. Het dashboard laat zien wat er is afgehandeld en wat de assistent heeft gesignaleerd.

Het bedrijf, **Zuiderkroon Installatietechniek** in Markhoven, bestaat niet. Alle leveranciers, klanten, documenten, bedragen en rekeningnummers zijn verzonnen. Dit is demo 2; demo 1 (de klantcontact-assistent) staat in de map erboven.

## Starten

1. Dubbelklik op `index.html`. De demo opent in je browser.
2. Meer is er niet nodig: geen server, geen installatie, geen internet. Alle data zit in het bestand zelf, dus het werkt ook als je alleen `index.html` doorstuurt of in een voorbeeldvenster opent.

Handig tijdens een demo:

- `index.html#dashboard` opent meteen het dashboard.
- **Demo resetten** (op het dashboard) zet alle documenten terug op open.
- **Voorbeeldsessie laden (gesimuleerd)** vult het dashboard met nagespeelde beoordelingen, met een gele waarschuwing erbij.
- **Goedgekeurde regels exporteren (CSV)** slaat de goedgekeurde boekingsregels op in je downloadmap.

## Wat is echt en wat is gesimuleerd

| Onderdeel | Status |
|---|---|
| Bedrijf, leveranciers, klanten, documenten, IBAN's | **Verzonnen.** Alle IBAN's bevatten "FICT" en bestaan niet. |
| Rekeningschema en btw-codes | **Voorbeeld.** Een echt bedrijf gebruikt de nummers uit zijn eigen boekhoudpakket. |
| Soort document, gegevens, meldingen, boekingsregel | **Vooraf gegenereerd** door de pipeline in deze map, met vaste regels. In de standaardstand komt er **geen AI-model** aan te pas. De pagina zelf roept nooit een AI aan. |
| Corrigeren, goedkeuren, afwijzen | **Werkt echt**, in je browser. |
| CSV-export | **Werkt echt.** Het bestand bevat alleen fictieve demodata. |
| Boeken in een boekhoud- of planningspakket | **Gesimuleerd.** Er is geen koppeling. Bij goedkeuren verandert alleen de status. |
| Documenten inlezen | **Vereenvoudigd.** De documenten zijn tekstbestanden. Pdf's, scans en foto's inlezen zit niet in deze demo. |
| Dashboardcijfers | **Echt gerekend** op basis van wat jij in de sessie klikt. De voorbeeldsessie is nagespeeld en heeft een waarschuwing. |
| Geschatte tijdwinst | **Een rekensom met een aanname** (minuten per document, zelf aan te passen). Geen meting. |
| Live-modus met de Claude API | **Gebouwd maar niet getest tegen de echte API.** Er was geen API-sleutel. |

## Mappen en bestanden

```
index.html                 de demo-pagina, met alle data erin
documenten/                de 25 binnengekomen documenten (tekstbestanden)
stamdata/leveranciers.csv  bekende leveranciers: IBAN, grootboekrekening, inkooporder verplicht ja/nee
stamdata/inkooporders.csv  openstaande inkooporders met bedrag
data/resultaten.json       dezelfde data als in index.html, om in te kijken
data/handlabels.csv        per document: soort en welke fouten erin horen te zitten
controle/                  8 nieuwe documenten met labels, om de regels eerlijk te toetsen
pipeline/                  Python-code die de documenten verwerkt
pipeline/tests/            automatische tests
docs/UITLEG.md             hoe elk onderdeel werkt, in gewone taal
docs/DEMOSCRIPT.md         script voor een schermopname van 2 minuten
BESLISSINGEN.md            alle keuzes met reden
RAPPORT.md                 wat werkt, hoe dat is gecontroleerd en wat niet is getest
```

## De pipeline draaien (optioneel)

Python 3 is nodig (getest met 3.13 op Windows 11), zonder extra pakketten. Open PowerShell **in de map `demo2-backoffice`**.

Resultaten opnieuw maken en in `index.html` zetten:

```powershell
py -m pipeline
```

Kijken hoe vaak de regels het eens zijn met de handlabels:

```powershell
py -m pipeline --evaluate
```

Tests draaien (zonder API-sleutel en zonder internet):

```powershell
py -m unittest discover -s pipeline/tests -t .
```

De pagina zichzelf laten testen: open `index.html?zelftest=1`. Onderaan verschijnt de uitslag.

### Hoe goed werken de vaste regels?

| Set | Soort document goed | Afwijkingen gevonden | Vals alarm |
|---|---|---|---|
| Demoset (25 documenten) | 25 van 25 | 16 van 16 | 0 |
| Controleset (8 nieuwe documenten) | 6 van 8 | 3 van 3 | 5 |

De demoset is geflatteerd: de regels zijn erop afgesteld en de fouten zijn er bewust in gezet. De controleset is pas geschreven toen de regels af waren, en de regels zijn daarna niet aangepast. Daar zie je het echte beeld: bij een andere opmaak mist de assistent velden en geeft hij onterechte meldingen. Een vals alarm kost de medewerker even tijd; een gemiste fout is erger. In deze kleine set is geen echte fout gemist, maar de set is te klein om daar iets op te bouwen.

### Live-modus (niet getest)

In live-modus leest een AI-model (Claude) elk document. De controles en de boekingsregel blijven eigen code. Alleen met `--live` én een ingestelde `ANTHROPIC_API_KEY`:

```powershell
$env:ANTHROPIC_API_KEY = "jouw-sleutel"
py -m pipeline --live
```

Let op:

- **Niet getest tegen de echte API.** Reken op een eerste keer uitproberen.
- De documenten **verlaten je laptop**: ze gaan naar de servers van Anthropic. Doe dit alleen met de verzonnen documenten, of met echte documenten nadat de eigenaar toestemming heeft gegeven.
- Het kost geld per document. Kijk vooraf naar de prijzen; een ander model kies je met `--model`.
- Mislukt een document, dan valt de pipeline voor dat document terug op de vaste regels.
- Dit overschrijft `index.html` en `data/resultaten.json`. Terugzetten: `git checkout -- index.html data/resultaten.json`.

## Beperkingen

- Alleen tekstbestanden; geen pdf, scan of foto.
- De vaste regels kennen alleen de opmaak van deze documenten. Zie de controleset.
- Er is geen koppeling met een boekhoud- of planningspakket.
- Je keuzes worden bewaard in de browser waarin je de demo opent. In een voorbeeldvenster worden ze mogelijk niet bewaard.
