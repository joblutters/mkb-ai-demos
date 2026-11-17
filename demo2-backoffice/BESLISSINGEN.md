# Beslissingen demo 2: Backoffice-assistent

Elke keuze die ik (Claude) zelf heb gemaakt, met de reden. Punten met **[NAKIJKEN]** vragen om jouw oordeel.
Demo 1 (de map erboven) is niet aangepast.

## Opzet

1. **Hetzelfde fictieve bedrijf, dezelfde huisstijl en dezelfde werkwijze als demo 1.** Zuiderkroon Installatietechniek in het verzonnen Markhoven. Eén `index.html`, geen bibliotheken, een Python-pipeline met alleen de standaardbibliotheek, vaste regels als standaard en een optionele, ongeteste live-modus. Zo zijn de twee demo's samen te laten zien en op dezelfde manier uit te leggen.

2. **De data zit ín `index.html`.** Jij vroeg dat de pagina ook in een voorbeeldvenster laadt zonder server. Demo 1 laadt een los `.js`-bestand en dat lukt in zo'n venster niet. De pipeline zet de data daarom tussen twee markeringen (`/*DATA-BEGIN*/` en `/*DATA-EINDE*/`) in de pagina. `data/resultaten.json` bevat dezelfde data, om in te kijken. Een test controleert dat beide gelijk zijn aan wat de pipeline maakt.

3. **25 documenten als tekstbestanden:** 10 inkoopfacturen, 8 orderformulieren, 7 afspraakverzoeken. Bewust platte tekst: pdf's en foto's inlezen vraagt extra software (OCR) en dat mocht niet. **[NAKIJKEN]** Zeg in een gesprek altijd dat echte post als pdf, foto of e-mail binnenkomt en dat dit deel niet in de demo zit. Dat staat ook op het tabblad "Over deze demo".

4. **In 16 van de 25 documenten zit bewust een fout of ontbrekend gegeven.** Dat is veel hoger dan in een echte postbak, maar anders is er in twee minuten weinig te laten zien. Het dashboard zegt erbij dat de foutdichtheid bewust hoog is.

5. **Stamgegevens als twee kleine CSV-bestanden** (`stamdata/leveranciers.csv` en `stamdata/inkooporders.csv`). Daarmee kan de assistent controles doen die een mens ook doet: klopt het IBAN met wat we kennen, hoort er een inkooporder bij, klopt het bedrag met die order. Alle IBAN's bevatten "FICT" en bestaan dus niet.

6. **Rekeningschema is een voorbeeld:** 7000 Inkoop materialen, 4300 Kantoorkosten, 4400 Bedrijfskleding, 4500 Autokosten, 1600 Crediteuren, 8000/8100 Omzet, 1300 Debiteuren. Btw-codes I21/I9 (inkoop) en V21 (verkoop) zijn verzonnen. **[NAKIJKEN]** Elk boekhoudpakket en elke boekhouder gebruikt andere nummers en codes. Zeg dat erbij.

7. **"Boekingsregel" betekent per soort iets anders.** Inkoopfactuur: inkoopboeking. Orderformulier: verkooporderregel. Afspraakverzoek: een regel voor de planning (datum, tijdvak, geschatte duur). Zo levert elk document een regel op die je kunt exporteren.

8. **Drie soorten meldingen:** *conflict* (gegevens spreken elkaar tegen, bijvoorbeeld een afwijkend IBAN), *ontbreekt* (verplicht gegeven niet gevonden) en *let op* (niet fout, wel het bekijken waard, bijvoorbeeld 9% btw of een onbekende leverancier).

9. **Goedkeuren bij een conflict of ontbrekend gegeven kan pas na het vinkje "Ik heb de meldingen gecontroleerd".** Dat dwingt de medewerker om naar de melding te kijken. Bij alleen "let op" is geen vinkje nodig.

10. **Een vaste "vandaag" (17 november 2026).** De controle "datum ligt in het verleden" vergelijkt met de ontvangstdatum van het document, of anders met deze vaste datum. Daardoor geeft de pipeline elke keer dezelfde uitkomst, ook volgend jaar.

11. **De controles rekenen met exacte bedragen** (Python `Decimal`) en met 2 cent marge voor afronding.

12. **Tijdwinst-aanname: 5 minuten zelf overtypen en controleren, 1,5 minuut een voorstel controleren, 2 minuten extra bij corrigeren.** Een startpunt, geen meting. **[NAKIJKEN]** Kies getallen waar je achter staat of vraag ze aan de ondernemer.

13. **De export bevat alleen goedgekeurde regels**, met de gecorrigeerde waarden. Afgewezen en open documenten staan er niet in. Kolommen gescheiden door puntkomma's, zodat het in een Nederlandse Excel opent.

## Live-modus

14. **In live-modus leest het AI-model alleen het document** (soort en velden). De controles en de boekingsregel blijven eigen code. Reden: rekenwerk en vergelijken met stamgegevens moet exact en uitlegbaar zijn; daar is een taalmodel niet voor nodig en niet het beste in.

15. **Live-modus vraagt om `--live` én `ANTHROPIC_API_KEY`**, net als demo 1, zodat er nooit per ongeluk documenten naar een API gaan. Standaardmodel `claude-opus-5-5`; ander model met `--model` of `BACKOFFICE_MODEL`. **[NAKIJKEN]** Kijk naar de prijzen voordat je het draait.

16. **Live-modus is niet getest tegen de echte API.** Er was geen sleutel. De tests gebruiken een nagemaakt antwoord.

## Controleset

17. **Acht extra documenten in `controle/`, geschreven nadat de regels af waren.** Andere opmaak dan de demoset: bedragen met "EUR" of "€ 105,-", labels zonder dubbele punt, een orderbevestiging en een afspraakverzoek als gewone e-mail, en een brief die geen van de drie soorten is. De regels zijn daarna niet aangepast. Uitkomst: soort 6 van 8 goed, alle 3 echte afwijkingen gevonden, en 5 valse meldingen. Dat staat in de demo op "Over deze demo".
    **[NAKIJKEN]** Ook deze set is door mij geschreven, net als de regels. Schrijf zelf een paar documenten zoals je ze uit de praktijk kent; dat is een eerlijkere toets.

18. **Inkooporder PO-2626 toegevoegd aan de stamgegevens**, zodat er in de controleset een factuur zonder fout kon zitten. Dit is stamdata, geen regel; de regels zelf zijn niet veranderd.

## Kritische review

Bekeken als sceptische ondernemer en als recruiter die een implementatieconsultant zoekt. De vijf zwakste punten en wat ik eraan heb gedaan:

19. **De tegel heette "Fouten gevonden", maar telt meldingen.** Een melding is een signaal, geen bewezen fout. Hernoemd naar "Afwijkingen gesignaleerd", met erbij hoeveel daarvan in al afgehandelde documenten zitten en dat de medewerker beslist of het een echte fout is. Jij vroeg om "errors caught"; ik vond deze eerlijkere naam beter. **[NAKIJKEN]** Wil je het anders noemen, dan staat de tekst in `index.html` bij `Afwijkingen gesignaleerd`.

20. **Een typfout bij het corrigeren kwam ongemerkt in de export.** Nu krijgt een bedrag dat niet als 1234,56 is geschreven, of een datum die niet als dd-mm-jjjj is geschreven, een rode rand, een uitleg, en is goedkeuren geblokkeerd tot het klopt.

21. **De export liet niet zien wat er aan de hand was geweest.** Een boekhouder of accountant wil weten welke goedgekeurde regels een melding hadden en of iemand die heeft bekeken. De export heeft nu de kolommen `meldingen`, `meldingen_gecontroleerd` en `goedgekeurd_om`.

22. **Een niet-herkend document kon worden goedgekeurd met een lege boekingsregel.** In de demoset komt dat niet voor, maar in de controleset en in live-modus wel. Goedkeuren is nu geblokkeerd met de uitleg "verwerk dit document handmatig en wijs het voorstel af".

23. **In een smal venster (zoals het voorbeeldvenster) liep de pagina rechts van het scherm.** Onder 800 pixels breed staan de lijst en het document nu onder elkaar. Gecontroleerd op 375 en 286 pixels breed: niets steekt meer buiten beeld, behalve de kwaliteitstabel, die binnen haar eigen kader horizontaal scrolt.

Wat ik bewust **niet** heb gedaan: de regels slimmer maken zodat de controleset beter scoort. Dan is het geen eerlijke toets meer.
