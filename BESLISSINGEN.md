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

## Fase 2: de pipeline

12. **De pagina toont nu de uitvoer van de regelgebaseerde pipeline, niet meer de handgeschreven set uit fase 1.**
    Reden: zo is alles wat je laat zien na te maken met één commando (`py -m pipeline`) en eerlijk uit te leggen. Een test controleert dat `data/resultaten.js` precies is wat de pipeline maakt.
    Nadeel: de concepten zijn vaste tekstblokken en dus algemener dan de handgeschreven antwoorden.
    De handgeschreven set staat nog in `data/archief/resultaten-fase1-handgeschreven.js`.
    **[NAKIJKEN]** Wil je in een demo liever de handgeschreven antwoorden tonen? Kopieer dat bestand dan over `data/resultaten.js`. Zeg er dan wel bij dat die antwoorden vooraf door een AI-model (Claude) zijn geschreven tijdens het bouwen, en niet door de pipeline. De test `test_results_file_matches_rule_based_output` wordt dan overgeslagen.

13. **De handgeschreven analyses uit fase 1 zijn hergebruikt als handlabels** (`data/handlabels.csv`). Met `py -m pipeline --evaluate` zie je hoe vaak de vaste regels het met die labels eens zijn. Let op: de regels zijn afgesteld op dezelfde 40 berichten, dus die score zegt weinig over nieuwe berichten.

14. **Regels = trefwoorden met gewichten.** Elke categorie heeft een lijst trefwoorden; de categorie met de hoogste score wint. Simpel, uitlegbaar, en bij elk resultaat staat welke trefwoorden de doorslag gaven ("Waarom"). Het is bewust geen slim taalmodel: het laat zien wat er zonder AI kan, en waar het ophoudt (bijvoorbeeld inhoudelijke vragen beantwoorden).

15. **CSV met puntkomma's en BOM.** Dan opent `data/berichten.csv` netjes in een Nederlandse Excel. De pipeline leest ook komma-gescheiden bestanden.

16. **Live-modus alleen met `--live` én een ingestelde `ANTHROPIC_API_KEY`.** Een sleutel die toevallig op de laptop staat is dus niet genoeg om klantberichten naar een API te sturen: je moet er bewust om vragen. Zonder sleutel valt `--live` terug op de vaste regels en zegt dat erbij.

17. **Live-modus gebruikt standaard het model `claude-opus-5-5`.** Dat is de standaardaanbeveling in de Claude API-documentatie die ik heb geraadpleegd. **[NAKIJKEN]** Voor 40 korte berichten is een goedkoper model waarschijnlijk ook goed genoeg; je kiest een ander model met `--model` of de omgevingsvariabele `KLANTCONTACT_MODEL`. Kijk naar de actuele prijzen voordat je het draait.

18. **Live-modus is niet getest tegen de echte API.** Er was geen sleutel. De tests gebruiken een nagemaakt antwoord. Of de echte API het verzoek accepteert, weet je pas na een eerste run met een sleutel.

19. **Als één bericht in live-modus mislukt, vallen we voor dat bericht terug op de vaste regels.** Zo is er altijd een compleet resultatenbestand. Bij elk resultaat staat in het veld `bron` of het van "regels" of "claude" komt.

20. **Code en commentaar in het Engels, meldingen op het scherm in het Nederlands.** Jij vroeg om Engelse code; de meldingen lees jij (en straks misschien een klant), dus die zijn Nederlands.
