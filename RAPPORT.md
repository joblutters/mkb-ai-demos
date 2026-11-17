# Rapport: Klantcontact-assistent

Stand: dinsdag 17 november 2026, rond 07:45 (lokale tijd). Gebouwd door Claude, zonder tussentijds overleg. Alle vier de fasen zijn af en staan elk in een eigen lokale git-commit.

## In het kort

- `index.html` is een werkende Nederlandse inbox-demo met 40 verzonnen klantberichten voor het fictieve bedrijf Zuiderkroon Installatietechniek.
- De analyses en concepten op de pagina komen uit de Python-pipeline in `pipeline/`, die met **vaste regels** werkt. Er komt in de standaardstand geen AI-model aan te pas.
- De **live-modus** met de Claude API is gebouwd maar **niet getest tegen de echte API**: er was geen API-sleutel.
- **Verzenden is gesimuleerd.** Er wordt nergens iets verstuurd.
- Er is niets gepusht, gedeployed of gepubliceerd, en er zijn geen accounts aangemaakt. Alles staat in deze map.

## Wat werkt, en hoe ik dat heb gecontroleerd

| Wat | Hoe gecontroleerd | Uitkomst |
|---|---|---|
| De pagina laadt vanaf de schijf (`file://`), zonder server of internet | Geopend in headless Chrome en headless Edge via een `file:///`-adres | Laadt, 40 berichten zichtbaar |
| Inbox, detail, goedkeuren, aanpassen, afwijzen, filteren, zoeken, dashboard, voorbeeldsessie, reset | Ingebouwde zelftest `index.html?zelftest=1`, gedraaid in headless Chrome en Edge | 27 van 27 controles geslaagd in beide browsers |
| Label "Demo-modus: resultaten vooraf gegenereerd" is zichtbaar | Zelftest, en met eigen ogen op schermafbeeldingen | Zichtbaar rechtsboven op elk tabblad |
| Uiterlijk op een laptopscherm | Schermafbeeldingen van 1366×768 bekeken: inbox, dashboard, Over deze demo | Past zonder overlap; twee schoonheidsfoutjes gevonden en hersteld |
| Goedkeuringen en aangepaste concepten blijven staan na verversen | Chrome aangestuurd met een script: goedkeuren, tekst aanpassen, pagina verversen, opnieuw uitlezen | 11 van 11 controles geslaagd |
| Dashboardcijfers en de rekensom voor tijdwinst | Zelftest: 1 ongewijzigd + 1 aangepast + 1 afgewezen geeft 33% en 4,5 minuut | Klopt |
| Pipeline: `py -m pipeline` leest `data/berichten.csv` en schrijft `data/resultaten.js` | Gedraaid; de pagina daarna opnieuw getest | 40 berichten verwerkt |
| Unittests zonder API-sleutel en zonder internet | `py -m unittest discover -s pipeline/tests -t .` | 54 tests, allemaal geslaagd |
| De pagina toont precies wat de pipeline maakt | Een test vergelijkt `data/resultaten.js` met een verse uitkomst van de regels | Gelijk |
| Zonder sleutel of zonder `--live` wordt de API nooit aangeroepen | Tests met een "verboden" netwerkfunctie die een fout geeft zodra ze wordt gebruikt | Geen aanroep |
| Hoe vaak de regels kloppen | `py -m pipeline --evaluate` tegen handlabels | Zie hieronder |

### Hoe vaak kloppen de vaste regels?

| Set | Categorie | Urgentie | Naam | Nummer |
|---|---|---|---|---|
| Demoset: 40 berichten waarop de regels zijn afgesteld | 40 van 40 | 38 van 40 | 40 van 40 | 40 van 40 |
| Controleset: 12 nieuwe berichten, geschreven toen de regels af waren | 7 van 12 | 6 van 12 | 11 van 12 | 12 van 12 |

De eerste rij is geflatteerd. De tweede rij is het eerlijke cijfer: op nieuwe berichten zitten vaste regels vaak mis. Ik heb de regels daarna bewust niet bijgesteld. Deze cijfers staan ook in de demo, op het tabblad "Over deze demo".

## Wat niet is getest

- **Live-modus tegen de echte Claude API.** Alleen de opbouw van het verzoek en het uitlezen van een nagemaakt antwoord zijn getest. Reken erop dat de eerste echte run iets oplevert dat moet worden bijgesteld.
- **Echt dubbelklikken in een zichtbaar venster.** Ik heb de pagina geopend in Chrome en Edge zonder venster, met hetzelfde `file:///`-adres dat een dubbelklik gebruikt. Dat is technisch hetzelfde, maar ik heb het venster niet gezien.
- **Het opslaan van het exportbestand.** De knop maakt een geldig CSV-bestand aan (gecontroleerd); of de browser het daarna in je downloadmap zet, heb ik niet gezien.
- **`data/berichten.csv` openen in Excel.** Het bestand is gemaakt voor een Nederlandse Excel (puntkomma's), maar ik heb het niet geopend.
- **Firefox, en andere schermformaten** dan 1366×768.
- **Andere Python-versies** dan 3.13.3. Let op: op deze laptop werkt `py`, niet `python` (dat verwijst naar de Microsoft Store).
- **Of de naam "Zuiderkroon" ergens echt bestaat.** Ik mocht niets online opzoeken.
- **Het nummer 0800-9009** (Nationaal Storingsnummer Gas en Stroom) komt uit mijn eigen kennis en is niet online nagekeken.
- **Het voorbeeldvenster in de Claude-app** laat de pagina zien zonder de databestanden. Je ziet daar de melding "Demodata niet gevonden". Dat ligt aan dat venster. Open de demo door te dubbelklikken op `index.html`.

## De vijf zwakste punten uit de review, en wat ik heb gedaan

Bekeken als sceptische ondernemer en als recruiter die een implementatieconsultant zoekt.

1. **Het eerste concept negeerde wat de klant schreef** (kraan was al dicht, klant kreeg de voicemail). Twee regels toegevoegd; het concept begint nu met een excuus en de actie zegt "nu terugbellen".
2. **Nergens was te zien wat een AI-model toevoegt.** Onder elk concept staat nu een uitklapblok met een antwoord dat vooraf door een AI-model is geschreven, met een duidelijk label dat het een voorbeeld is.
3. **De regels waren alleen getoetst op hun eigen oefenstof.** Controleset van 12 nieuwe berichten toegevoegd; de eerlijke score staat in de demo en in de README.
4. **De assistent liet niet zien wanneer hij twijfelde.** Label "Onzeker" toegevoegd.
5. **Beoordelingen waren niet te exporteren**, terwijl het pilotvoorstel op meten leunt. Exportknop toegevoegd.

## Beslissingen die jij moet nakijken

Alle keuzes staan met reden in `BESLISSINGEN.md`. Deze vragen om jouw oordeel:

1. **De bedrijfsnaam Zuiderkroon** (beslissing 1). Zoek even op of die naam ergens bestaat. Zo ja, vervang hem in `pipeline/config.py`, `index.html` en de twee `.js`-bestanden in `data/`.
2. **Het uitklapblok met AI-antwoorden** (beslissing 22). **Besloten op 17 november 2026: het blok blijft.** Het laat het verschil tussen regels en AI zien. Let er in een demo op dat een kijker niet onthoudt dat "de AI" het deed: het voorbeeld is vooraf gemaakt en de live-modus is niet getest.
3. **De lage score op de controleset tonen** (beslissing 23). Ik vind dat het je sterker maakt, omdat je laat zien dat je meet. Het is jouw portfolio.
4. **De controleset is door mij geschreven** (beslissing 23). Schrijf zelf tien berichten zoals jij ze uit de praktijk kent; dat is een zuiverdere toets.
5. **De aannames voor tijdwinst**: 4, 1 en 1,5 minuut (beslissing 8). Kies getallen waar je achter staat.
6. **De pagina toont regeluitvoer, geen AI-uitvoer** (beslissing 12). Dat maakt de demo eerlijk en na te maken, maar minder indrukwekkend.
7. **Het model voor de live-modus** is `claude-opus-5-5` (beslissing 17). Voor dit werk is een goedkoper model waarschijnlijk genoeg. Kijk naar de prijzen voordat je het draait.
8. **Live-modus vraagt om `--live` én een sleutel** (beslissing 16), zodat er nooit per ongeluk berichten naar een API gaan.
9. **Het noodnummer 0800-9009 in het concept over een gaslucht** (beslissing 2). Controleer het nummer.
10. **Geen "meneer" of "mevrouw" in de aanhef** (beslissing 4). Bewust, maar het leest iets minder vertrouwd.

## Jouw drie volgende stappen

1. **Loop de demo zelf door.** Dubbelklik op `index.html`, volg `docs/DEMOSCRIPT.md` met een stopwatch en lees `docs/UITLEG.md`. Beslis daarna over de punten hierboven, vooral 1 en 3.
2. **Probeer de live-modus één keer, met alleen de verzonnen berichten.** Zet een API-sleutel in `ANTHROPIC_API_KEY`, draai `py -m pipeline --live` en kijk op het tabblad "Over deze demo" hoe de demoset dan scoort. Pas daarna kun je eerlijk zeggen dat de AI-stand werkt. Maak eerst een kopie van `data/resultaten.js`, of zet de oude terug met `git checkout data/resultaten.js`.
3. **Maak de opname en vul het pilotvoorstel in.** Neem de schermopname van 2 minuten op, schrijf tien eigen controleberichten, en vul `docs/PILOTVOORSTEL.md` in voor een eerste ondernemer.

DEMO KLAAR
