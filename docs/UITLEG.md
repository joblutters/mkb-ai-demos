# Uitleg: hoe werkt elk onderdeel?

Dit document legt de demo uit in gewone taal, zodat je bij elke vraag eerlijk kunt vertellen wat er gebeurt. Lees het één keer helemaal; daarna kun je per kopje terugzoeken.

## 1. Het grote plaatje

Er zijn twee losse delen:

1. **De pipeline** (map `pipeline/`, Python). Die leest de klantberichten uit `data/berichten.csv`, bedenkt bij elk bericht een analyse en een conceptantwoord, en schrijft alles naar `data/resultaten.js`. Dit draai je vooraf, één keer.
2. **De pagina** (`index.html`). Die laadt `data/resultaten.js` en toont de inbox en het dashboard. De pagina bedenkt zelf niets: ze laat zien wat de pipeline heeft klaargezet, en houdt bij wat jij goedkeurt, aanpast of afwijst.

Daarom staat er bovenin "Demo-modus: resultaten vooraf gegenereerd". Tijdens de demo wordt er niets berekend door een AI en gaat er niets het internet op.

```
data/berichten.csv  ->  pipeline (Python)  ->  data/resultaten.js  ->  index.html (browser)
```

## 2. De pagina (`index.html`)

Eén bestand met drie soorten inhoud: de opbouw (HTML), het uiterlijk (CSS) en het gedrag (JavaScript). Er worden geen onderdelen van internet geladen, dus de pagina werkt ook zonder verbinding.

**Inbox.** Links de lijst met berichten, rechts het gekozen bericht. De lijst staat standaard op urgentie: eerst open berichten met urgentie hoog, dan normaal, dan laag. Je kunt zoeken en filteren op status en categorie.

**Detail.** Bij een bericht zie je:

- het bericht van de klant, precies zoals het binnenkwam;
- de analyse: categorie, urgentie, naam, opdracht- of factuurnummer en de datum die de klant noemt. Staat er "niet gevonden in bericht", dan stond het er niet in of hebben de regels het gemist;
- de voorgestelde actie voor de medewerker, en onder "Waarom" de trefwoorden die tot deze indeling leidden;
- het conceptantwoord, in een tekstvak dat je kunt aanpassen.

**Knoppen.**

- *Goedkeuren en versturen*: zet de status op goedgekeurd. Er wordt **niets verstuurd**. De pagina onthoudt of je de tekst had aangepast.
- *Afwijzen*: het concept wordt niet gebruikt; de medewerker handelt het bericht zelf af.
- *Concept herstellen*: zet de oorspronkelijke tekst terug.
- *Heropenen*: maakt een beoordeeld bericht weer open.

**Onthouden.** Je keuzes worden bewaard in het geheugen van je browser (dat heet `localStorage`). Daardoor blijft de stand staan als je de pagina ververst. Er gaat niets naar een server. "Demo resetten" wist alles.

**Dashboard.** Vier tegels en drie grafieken:

- *Berichten in de inbox*: het totaal (40).
- *Beoordeeld*: hoeveel berichten jij hebt goedgekeurd of afgewezen.
- *Goedgekeurd zonder wijziging*: van de beoordeelde berichten, het deel waar het concept ongewijzigd is goedgekeurd. Dit is de belangrijkste graadmeter: hoe vaker een concept zonder aanpassing goed is, hoe meer werk de assistent overneemt.
- *Geschatte tijdwinst*: een rekensom, zie hieronder.
- Grafieken: aantal berichten per categorie, per urgentie en per kanaal, en een balk met wat er met de concepten is gebeurd.

**De rekensom voor tijdwinst.** Die gebruikt drie getallen die je op het dashboard zelf kunt aanpassen:

- zelf een bericht beantwoorden: 4 minuten;
- een concept controleren: 1 minuut;
- extra tijd als je het concept aanpast: 1,5 minuut.

Voor elk concept dat ongewijzigd is goedgekeurd rekent de pagina 4 − 1 = 3 minuten winst. Voor elk aangepast concept 4 − 1 − 1,5 = 1,5 minuut. Afgewezen en open berichten tellen niet mee. **Deze getallen zijn een aanname en geen meting.** In een pilot meet je de echte tijden.

**Voorbeeldsessie.** De knop "Voorbeeldsessie laden (gesimuleerd)" doet alsof een medewerker 35 berichten heeft beoordeeld (20 ongewijzigd goedgekeurd, 10 aangepast, 5 afgewezen). Handig voor een schermopname van het dashboard. Het dashboard toont dan een gele waarschuwing, omdat deze cijfers nagespeeld zijn.

**Zelftest.** Open je `index.html?zelftest=1`, dan speelt de pagina zelf een aantal handelingen na (goedkeuren, aanpassen, afwijzen, filteren, dashboard) en toont onderaan of alles klopte. De zelftest werkt in een tijdelijk geheugen en raakt je opgeslagen demo niet aan.

## 3. De gegevensbestanden (map `data/`)

- `berichten.csv`: de 40 verzonnen klantberichten. Kolommen: `id`, `kanaal` (email, whatsapp of formulier), `ontvangen`, `afzender`, `contact`, `onderwerp`, `tekst`. Je kunt het openen in Excel.
- `resultaten.js`: wat de pagina laadt. Het is een klein JavaScript-bestand met daarin alle berichten plus de analyse. Het is een `.js`-bestand en geen `.json`, omdat een browser om veiligheidsredenen geen losse gegevensbestanden van je eigen schijf mag inlezen, maar wel een script.
- `handlabels.csv`: per bericht de categorie, urgentie, naam en het nummer zoals die met de hand zijn vastgesteld. Dit is het "antwoordenblad" waarmee je de regels controleert.
- `archief/resultaten-fase1-handgeschreven.js`: de eerste versie van de resultaten, met antwoorden die vooraf door een AI-model (Claude) zijn uitgeschreven tijdens het bouwen. Wordt niet gebruikt door de pagina.

## 4. De pipeline (map `pipeline/`)

Je start hem met `py -m pipeline`. Per bericht gebeuren vier dingen.

**Stap 1: categorie bepalen** (`rules.py`). Voor elke categorie is er een lijst trefwoorden met een gewicht. Voorbeeld: "foutcode" en "geen warm water" tellen voor *storing*, "factuur" voor *factuur*, "tweede keer" en "belachelijk" voor *klacht*. De pipeline telt per categorie de gewichten op van de trefwoorden die in het bericht staan. De categorie met de hoogste score wint. Is er geen enkel trefwoord gevonden, dan wordt het *algemene vraag* (als er een vraagteken in staat) of *overig*.

**Stap 2: urgentie bepalen** (`rules.py`). Elke categorie heeft een standaard (storing: normaal, vraag: laag). Daarna kijken de regels naar signalen:

- een gaslucht of koolmonoxide is altijd **hoog**;
- "spoed", "zo snel mogelijk", geen verwarming, lekkage of een ketel met te lage druk maken een storing **hoog**;
- "tweede keer" of dreigen met opzeggen maakt een klacht **hoog**;
- schrijft de klant "geen haast", dan gaat de urgentie omlaag.

**Stap 3: gegevens eruit halen** (`rules.py`). Met vaste patronen:

- nummers die eruitzien als `ZK-41872` (opdracht) of `F2026-1187` (factuur);
- datums zoals "19 november", "12-11", "vorige week dinsdag" of "morgen";
- de naam: eerst de afzender als die een volledige naam is; anders een naam in het bericht zelf, bijvoorbeeld na "Mvg" of aan het eind.

**Stap 4: actie en concept maken** (`drafts.py`). Per categorie en soort bericht ligt er een vast tekstblok klaar, bijvoorbeeld voor een lekkage, een verzette afspraak of een verzoek om een betalingsregeling. De pipeline kiest het passende blok en vult de aanhef, het nummer en de ondertekening in. E-mail en formulier krijgen "u", WhatsApp krijgt "je". De aanhef raadt nooit of iemand man of vrouw is.

Belangrijk om eerlijk te kunnen zeggen: **dit zijn vaste regels, geen kunstmatige intelligentie.** Ze doen het goed op deze 40 berichten omdat ze daarop zijn afgesteld. Bij een inhoudelijke vraag kunnen de regels niets anders dan een ontvangstbevestiging klaarzetten.

**Opslaan** (`storage.py`). Leest het CSV-bestand en schrijft `resultaten.js`.

**Controleren** (`evaluate.py`). `py -m pipeline --evaluate` vergelijkt de uitkomst van de regels met `handlabels.csv` en laat per onderdeel zien hoeveel er klopt en welke berichten afwijken.

## 5. Live-modus (`live.py`)

Met `py -m pipeline --live` en een ingestelde `ANTHROPIC_API_KEY` stuurt de pipeline elk bericht naar de Claude API. Het AI-model krijgt een vaste instructie mee (wie het bedrijf is, welke categorieën er zijn, hoe het antwoord eruit moet zien) en geeft de analyse en het concept terug. De pipeline controleert of het antwoord bruikbaar is. Zo niet, dan gebruikt ze voor dat bericht de vaste regels.

Het verschil met de regels: een AI-model begrijpt de tekst en kan een antwoord schrijven dat op de inhoud ingaat, ook bij berichten die niet op de trefwoorden lijken.

**Wat je hierover eerlijk moet zeggen:**

- Deze modus is gebouwd maar **niet uitgeprobeerd met de echte API**, omdat er geen sleutel was.
- In deze modus gaan de berichten naar de servers van Anthropic. Voor echte klantberichten heb je toestemming van het bedrijf nodig en moeten er afspraken zijn over wat er met die gegevens gebeurt.
- Het kost geld per verwerkt bericht.

## 6. De tests (map `pipeline/tests/`)

Tests zijn kleine programma's die controleren of de code doet wat hij moet doen. Je draait ze met:

```powershell
py -m unittest discover -s pipeline/tests -t .
```

- `test_rules.py`: herkent de pipeline elke categorie, klopt de urgentie, worden nummers, datums en namen goed gevonden, en zijn de concepten netjes opgebouwd?
- `test_storage_cli.py`: werkt het lezen en schrijven van bestanden, de opdrachtregel, en de vergelijking met de handlabels? En is `data/resultaten.js` precies wat de pipeline maakt?
- `test_live.py`: bouwt de live-modus een goed verzoek op en leest ze een antwoord goed uit? Dit gebeurt met een **nagemaakt** antwoord; er wordt geen verbinding gemaakt.

Alle tests werken zonder API-sleutel en zonder internet.

## 7. Git

De map is een lokale git-opslag: elke bouwfase is vastgelegd als een "commit". Zo kun je terugkijken wat er wanneer is veranderd (`git log`). Er is geen koppeling met GitHub of een andere dienst.

## 8. Vragen die je kunt krijgen

**"Is dit AI?"** De pagina toont resultaten die vooraf zijn klaargezet. In deze demo zijn ze gemaakt met vaste regels. De pipeline heeft ook een stand waarin een AI-model (Claude) het werk doet; die stand is gebouwd maar nog niet met de echte dienst getest.

**"Verstuurt dit echt mail?"** Nee. Verzenden is gesimuleerd. Een koppeling met een mailbox of WhatsApp is er niet.

**"Hoe vaak zit het fout?"** Op de 40 demoberichten wijken de regels bij 2 berichten af van de handlabels (allebei de urgentie). Dat zegt weinig over nieuwe berichten, want de regels zijn op deze berichten afgesteld. Hoe goed het werkt bij een echt bedrijf moet je meten in een pilot.

**"Hoeveel tijd bespaart dit?"** Dat weet niemand vooraf. Het dashboard rekent met een aanname die je zelf kunt aanpassen. In een pilot meet je eerst hoe lang het nu duurt en daarna hoe lang het met concepten duurt.

**"Wat gebeurt er met de gegevens van mijn klanten?"** In deze demo: niets, alles is verzonnen en blijft op de laptop. Bij een pilot met echte berichten en een AI-model gaan de berichten naar de leverancier van dat model. Daarover moeten vooraf afspraken worden gemaakt.

**"Kan het een bericht zelf versturen zonder dat iemand kijkt?"** Nee, en dat is bewust. Een mens keurt elk antwoord goed.
