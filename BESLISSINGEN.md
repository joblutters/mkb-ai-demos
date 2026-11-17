# Beslissingen

Elke keuze die ik (Claude) zelf heb gemaakt tijdens het bouwen, met de reden.
Punten met **[NAKIJKEN]** zijn keuzes waar jij als eigenaar van de demo iets van moet vinden.

## Fase 1: de pagina

1. **Fictief bedrijf: "Zuiderkroon Installatietechniek" in "Markhoven".**
   Een installatiebedrijf (cv, warmtepompen, airco, sanitair) levert herkenbare berichten op: storingen, afspraken, offertes, facturen.
   Markhoven is een verzonnen dorp, zodat geen echt bedrijf of adres wordt geraakt.
   **[NAKIJKEN]** Ik heb niet online kunnen controleren of ergens een bedrijf met de naam Zuiderkroon bestaat (niets mocht de laptop verlaten). Zoek de naam even op voordat je de demo aan iemand laat zien.

2. **Geen echte merken, bedrijven of personen.** Ketelmerken zijn weggelaten, e-mailadressen eindigen op `.example` (een domein dat niet kan bestaan), telefoonnummers staan er niet in.
   Uitzondering: in het bericht over een gaslucht noemt het concept het Nationaal Storingsnummer Gas en Stroom (0800-9009). Dat is een publiek noodnummer; een antwoord over gaslucht zonder dat nummer zou onverantwoord zijn. **[NAKIJKEN]** Controleer het nummer zelf nog één keer.

3. **Acht categorieën:** storing, afspraak, offerte, factuur en betaling, klacht, onderhoudscontract, algemene vraag, overig. Drie urgenties: hoog, normaal, laag. Genoeg om een verdeling te laten zien, weinig genoeg om in één oogopslag te snappen.

4. **Aanhef zonder "meneer" of "mevrouw".** De concepten beginnen met "Beste Voornaam Achternaam" (e-mail, formulier) of "Hoi Voornaam" (WhatsApp). Een geslacht raden op basis van een naam gaat vroeg of laat fout, en dat is pijnlijker dan een neutrale aanhef. Alleen als de klant het zelf schrijft ("Mevr. Koster") wordt het overgenomen.

5. **Concepten beloven niets wat de tool niet kan weten.** Geen exacte tijden of prijzen; wel "we bellen u vandaag". De medewerker blijft degene die iets toezegt.

6. **Eén HTML-bestand, geen bibliotheken.** Alle opmaak en logica staan in `index.html`, de data in `data/resultaten.js`. Daardoor werkt dubbelklikken zonder server, installatie of internet. Een `.js`-bestand in plaats van `.json`, omdat een browser een json-bestand niet mag inladen vanaf de eigen schijf.

7. **Keuzes worden bewaard in de browser (localStorage).** Zo blijft de stand staan als je de pagina ververst tijdens een demo. Knop "Demo resetten" zet alles terug. Er gaat niets naar internet.

8. **Tijdwinst = rekensom met zichtbare, instelbare aanname.** Standaard: zelf beantwoorden 4 min, concept controleren 1 min, aanpassen 1,5 min extra. Die getallen zijn een startpunt en geen meting. **[NAKIJKEN]** Kies getallen waar je zelf achter staat, of vraag ze aan de ondernemer tijdens het gesprek.

9. **"Goedgekeurd zonder wijziging" telt alleen wat jij in de sessie klikt.** Het dashboard begint dus leeg. Voor een opname is er de knop "Voorbeeldsessie laden (gesimuleerd)", met een gele waarschuwing dat die beoordelingen nagespeeld zijn. Zo staat er nooit een verzonnen percentage zonder label.

10. **Ingebouwde zelftest via `index.html?zelftest=1`.** Die speelt goedkeuren, aanpassen, afwijzen, filteren en het dashboard na en toont de uitslag onderaan. Zo kon ik de pagina in een headless browser controleren, en kun jij het na een wijziging ook. De zelftest raakt je opgeslagen demo niet aan.

11. **Git: lokaal, branch `main`, met jouw bestaande git-naam.** Geen remote, geen push.
