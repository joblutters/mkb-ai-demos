# Klantcontact-assistent (demo)

Een demo van een inbox-hulp voor een klein bedrijf. De assistent leest binnengekomen klantberichten (e-mail, WhatsApp, contactformulier), bepaalt per bericht de categorie en urgentie, haalt naam, nummer en datum eruit, stelt een vervolgactie voor en zet een conceptantwoord klaar. Een medewerker past aan, keurt goed of wijst af. Het dashboard laat zien wat er binnenkomt en wat er met de concepten gebeurt.

Het bedrijf in de demo, **Zuiderkroon Installatietechniek** in Markhoven, bestaat niet. Alle klanten, berichten, nummers en adressen zijn verzonnen.

## Starten

1. Dubbelklik op `index.html`. De demo opent in je browser.
2. Meer is er niet nodig: geen server, geen installatie, geen internet.

Handig tijdens een demo:

- `index.html#dashboard` opent meteen het dashboard.
- De knop **Demo resetten** (op het dashboard) zet alle berichten terug op open.
- De knop **Voorbeeldsessie laden (gesimuleerd)** vult het dashboard met nagespeelde beoordelingen. Er verschijnt dan een gele waarschuwing.

## Wat is echt en wat is gesimuleerd

| Onderdeel | Status |
|---|---|
| Bedrijf, klanten, berichten, nummers | **Verzonnen.** Geen echte bedrijven, personen of klantdata. |
| Categorie, urgentie, gegevens, actie, concept | **Vooraf gegenereerd** door de pipeline in deze map, met vaste regels en tekstblokken. In de standaardstand komt er **geen AI-model** aan te pas. De pagina zelf roept nooit een AI aan. |
| Bewerken, goedkeuren, afwijzen | **Werkt echt**, in je browser. |
| Verzenden | **Gesimuleerd.** Er wordt nooit iets verstuurd; alleen de status verandert. |
| Dashboardcijfers | **Echt gerekend** op basis van wat jij in de sessie klikt. De voorbeeldsessie is nagespeeld en heeft een waarschuwing. |
| Geschatte tijdwinst | **Een rekensom met een aanname** (minuten per bericht, zelf aan te passen). Geen meting. |
| Live-modus met de Claude API | **Gebouwd maar niet getest tegen de echte API.** Er was geen API-sleutel beschikbaar. Alleen de opbouw van het verzoek en het lezen van een antwoord zijn getest met een nagemaakt antwoord. |
| Koppeling met een echte mailbox of WhatsApp | **Bestaat niet.** De berichten komen uit een CSV-bestand. |

## Mappen en bestanden

```
index.html              de demo-pagina (opmaak en logica in één bestand)
data/berichten.csv      de 40 klantberichten (invoer; opent in Excel)
data/resultaten.js      de resultaten die de pagina laadt (uitvoer van de pipeline)
data/handlabels.csv     met de hand gemaakte labels, om de regels te controleren
data/archief/           de handgeschreven set uit de eerste bouwfase
pipeline/               Python-code die berichten.csv omzet naar resultaten.js
pipeline/tests/         automatische tests
docs/UITLEG.md          hoe elk onderdeel werkt, in gewone taal
docs/DEMOSCRIPT.md      script voor een schermopname van 2 minuten
docs/PILOTVOORSTEL.md   sjabloon voor een pilotvoorstel van één pagina
BESLISSINGEN.md         alle keuzes die tijdens het bouwen zijn gemaakt, met reden
RAPPORT.md              wat werkt, hoe dat is gecontroleerd en wat niet is getest
```

## De pipeline draaien (optioneel)

Je hebt Python 3 nodig (getest met Python 3.13 op Windows 11). Er zijn geen extra pakketten nodig. Open PowerShell in deze map.

De resultaten opnieuw maken met de vaste regels:

```powershell
py -m pipeline
```

Kijken hoe vaak de regels het eens zijn met de handlabels:

```powershell
py -m pipeline --evaluate
```

De tests draaien (werkt zonder API-sleutel en zonder internet):

```powershell
py -m unittest discover -s pipeline/tests -t .
```

De pagina zichzelf laten testen: open `index.html?zelftest=1` in de browser. Onderaan de pagina verschijnt de uitslag.

### Live-modus (niet getest)

In live-modus stuurt de pipeline elk bericht naar de Claude API en laat een AI-model de analyse en het concept maken. Dat gebeurt alleen als je er zelf om vraagt met `--live` én de omgevingsvariabele `ANTHROPIC_API_KEY` is ingesteld:

```powershell
$env:ANTHROPIC_API_KEY = "jouw-sleutel"
py -m pipeline --live
```

Let op:

- **Dit is niet getest tegen de echte API.** Reken op een eerste keer uitproberen en mogelijk een foutmelding oplossen.
- In live-modus **verlaten de berichten je laptop**: ze gaan naar de servers van Anthropic. Doe dit alleen met de verzonnen demoberichten, of met echte berichten nadat de eigenaar van die gegevens daarvoor toestemming heeft gegeven.
- Het gebruik van de API kost geld. Kijk vooraf naar de actuele prijzen en kies eventueel een ander model met `--model`.
- Mislukt een bericht, dan valt de pipeline voor dat bericht terug op de vaste regels.

## Beperkingen

- De vaste regels zijn afgesteld op deze 40 berichten. Op andere berichten zullen ze vaker fout zitten.
- De regels kunnen een inhoudelijke vraag niet beantwoorden; het concept is dan alleen een ontvangstbevestiging.
- Namen herkennen werkt met eenvoudige patronen en gaat bij ongewone schrijfwijzen mis.
- Je keuzes worden bewaard in de browser waarin je de demo opent. Een andere browser of laptop begint leeg.
