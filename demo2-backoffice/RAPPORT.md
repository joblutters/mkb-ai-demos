# Rapport: Backoffice-assistent (demo 2)

Stand: dinsdag 17 november 2026, avond. Gebouwd door Claude, zonder tussentijds overleg. Het werk is in twee delen gedaan: het eerste deel stopte door een gebruikslimiet voordat er iets was gecommit. Bij de hervatting heb ik eerst de echte stand gecontroleerd (tests, pagina openen) en die stand gecommit voordat ik verder ging. Elk werkend onderdeel staat daarna in een eigen lokale git-commit. Demo 1 is niet aangepast.

## In het kort

- `index.html` is een werkende Nederlandse demo met 25 verzonnen documenten: 10 inkoopfacturen, 8 orderformulieren en 7 afspraakverzoeken, voor het fictieve Zuiderkroon Installatietechniek.
- Per document: soort, herkende gegevens, meldingen over ontbrekende of tegenstrijdige gegevens, en een voorgestelde boekingsregel die je kunt corrigeren, goedkeuren of afwijzen. Goedgekeurde regels exporteer je als CSV. Het dashboard toont afgehandelde documenten, het aandeel zonder wijziging goedgekeurd, gesignaleerde afwijkingen en een geschatte tijdwinst met de aanname erbij.
- Alle data zit in `index.html` zelf, zodat de pagina ook laadt in een voorbeeldvenster zonder server.
- Het lezen gebeurt met **vaste regels**, geen AI-model. De **live-modus** met de Claude API is gebouwd maar **niet getest tegen de echte API**: er was geen sleutel.
- **Boeken is gesimuleerd.** Er is geen koppeling met een boekhoud- of planningspakket.
- Niets gepusht, gedeployed of gepubliceerd; geen accounts aangemaakt.

## Wat werkt, en hoe ik dat heb gecontroleerd

| Wat | Hoe gecontroleerd | Uitkomst |
|---|---|---|
| Pagina laadt vanaf de schijf (`file://`) | Geopend in headless Chrome en headless Edge via een `file:///`-adres | Laadt, 25 documenten |
| Pagina laadt in een voorbeeldvenster | Geopend in het browservenster van de Claude-app; dat laadt de pagina als losse tekst, zonder de map eromheen | 25 documenten, demo-label zichtbaar, geen foutmelding |
| Lijst, detail, meldingen, vinkje, goedkeuren, corrigeren, afwijzen, invoercontrole, blokkade bij onbekend document, export-inhoud, filteren, zoeken, dashboard, voorbeeldsessie, reset | Ingebouwde zelftest `index.html?zelftest=1` in headless Chrome en Edge | 32 van 32 controles geslaagd in beide browsers |
| Keuzes en correcties blijven staan na verversen | Chrome aangestuurd met een script: goedkeuren, corrigeren, verversen, opnieuw uitlezen | 6 van 6 controles geslaagd |
| Uiterlijk op een laptopscherm | Schermafbeeldingen op 1366×768 bekeken: documenten, dashboard | Leesbaar, geen overlap |
| Uiterlijk in een smal venster | Gemeten op 375 en 286 pixels breed | Niets steekt buiten beeld; de kwaliteitstabel scrolt binnen haar kader |
| Pipeline: `py -m pipeline` | Gedraaid; zet de data in `index.html` en `data/resultaten.json` | 25 documenten verwerkt, 16 met een of meer meldingen |
| Unittests zonder sleutel en zonder internet | `py -m unittest discover -s pipeline/tests -t .` in `demo2-backoffice` | 33 tests, allemaal geslaagd |
| De pagina bevat precies wat de pipeline maakt | Test vergelijkt de data in `index.html` met een verse run | Gelijk |
| Zonder sleutel of zonder `--live` geen netwerkverkeer | Tests met een netwerkfunctie die een fout geeft zodra ze wordt gebruikt | Geen aanroep |
| Demo 1 onaangeroerd | `git status` en `git diff` buiten `demo2-backoffice` | Geen wijzigingen |

### Hoe goed werken de vaste regels?

| Set | Soort goed | Afwijkingen gevonden | Gemist | Vals alarm |
|---|---|---|---|---|
| Demoset (25 documenten) | 25 van 25 | 16 van 16 | 0 | 0 |
| Controleset (8 nieuwe documenten) | 6 van 8 | 3 van 3 | 0 | 5 |

De demoset is geflatteerd: de regels zijn erop afgesteld en de fouten zijn er bewust in gezet. De controleset heb ik pas geschreven toen de regels af waren, en de regels heb ik daarna niet aangepast. Daar mist de assistent een orderbevestiging en een afspraakverzoek die als gewone e-mail binnenkomen, en hij geeft valse meldingen bij een andere opmaak van bedragen en labels. Deze cijfers staan ook in de demo op "Over deze demo".

## Wat niet is getest

- **Live-modus tegen de echte Claude API.** Alleen de opbouw van het verzoek en het uitlezen van een nagemaakt antwoord.
- **Echt dubbelklikken in een zichtbaar venster.** Wel hetzelfde `file:///`-adres in headless Chrome en Edge.
- **Het daadwerkelijk opslaan van het CSV-bestand** in de downloadmap. De inhoud is getest, het opslaan niet gezien.
- **Het CSV-bestand openen in Excel of inlezen in een boekhoudpakket.**
- **Bewaren van keuzes in het voorbeeldvenster.** Daar mag de pagina mogelijk niets opslaan; de demo werkt dan wel, maar na verversen is de sessie weg.
- **Firefox**, en **Python** anders dan 3.13.3.
- **Of de bedrijfs- en leveranciersnamen ergens echt bestaan.** Ik mocht niets online opzoeken.

## De vijf zwakste punten uit de review, en wat ik heb gedaan

1. **"Fouten gevonden" was te stellig**: het zijn meldingen. Tegel heet nu "Afwijkingen gesignaleerd".
2. **Typfouten bij het corrigeren kwamen ongemerkt in de export.** Bedragen en datums worden nu gecontroleerd; goedkeuren is geblokkeerd tot het klopt.
3. **De export liet niet zien wat er gesignaleerd was.** Nu met kolommen voor meldingen, het vinkje en het tijdstip.
4. **Een niet-herkend document kon met een lege regel worden goedgekeurd.** Nu geblokkeerd.
5. **In een smal venster liep de pagina buiten beeld.** Nu passend gemaakt.

## Beslissingen die jij moet nakijken

Alle keuzes staan met reden in `BESLISSINGEN.md`. Deze vragen om jouw oordeel:

1. **Tekstbestanden in plaats van pdf's** (beslissing 3). Zeg in elk gesprek dat het inlezen van pdf's, scans en foto's niet in de demo zit.
2. **16 van 25 documenten met een fout** (beslissing 4). Goed voor een demo van twee minuten, maar veel hoger dan in het echt.
3. **Het voorbeeld-rekeningschema en de btw-codes** (beslissing 6). Elk pakket heeft eigen nummers.
4. **De tijdwinst-aanname** van 5, 1,5 en 2 minuten (beslissing 12).
5. **"Afwijkingen gesignaleerd" in plaats van "fouten gevonden"** (beslissing 19).
6. **De controleset is door mij geschreven** (beslissing 17). Schrijf zelf een paar documenten voor een eerlijkere toets.
7. **Model voor de live-modus** (`claude-opus-5-5`, beslissing 15). Kijk naar de prijzen; een goedkoper model is waarschijnlijk genoeg.
8. **In live-modus leest het model, eigen code rekent** (beslissing 14). Dat maakt de controles uitlegbaar, maar het model kan geen fouten vinden die de regels niet kennen.

## Jouw drie volgende stappen

1. **Loop de demo zelf door.** Dubbelklik op `index.html`, volg `docs/DEMOSCRIPT.md` met een stopwatch en lees `docs/UITLEG.md`. Beslis over de punten hierboven, vooral 1, 2 en 3.
2. **Probeer de live-modus één keer met alleen de verzonnen documenten**, en draai daarna `py -m pipeline --evaluate` met de documenten uit `controle/`. Pas dan kun je zeggen of een AI-model de zwakke plek van de regels oplost. Zet daarna desgewenst de regelversie terug met `git checkout -- index.html data/resultaten.json`.
3. **Open de export in Excel** en vraag een boekhouder of het formaat bruikbaar is voor het pakket dat een eerste klant gebruikt. Dat is de stap die in een pilot het verschil maakt tussen een demo en iets wat werk scheelt.

DEMO 2 KLAAR
