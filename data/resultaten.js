// Klantcontact-assistent - resultaten (fictieve demodata). Gemaakt door: py -m pipeline
// Niet met de hand aanpassen; alles na het =-teken is geldige JSON.
window.KLANTCONTACT_DATA = {
 "meta": {
  "bedrijf": "Zuiderkroon Installatietechniek",
  "plaats": "Markhoven (fictief dorp bij Breda)",
  "modus": "demo",
  "bron": "regels",
  "bron_label": "Regelgebaseerde pipeline (vaste regels en tekstblokken, geen AI-model)",
  "gegenereerd_op": "2026-11-17T07:38",
  "kwaliteit": {
   "demoset": {
    "totaal": 40,
    "categorie": 40,
    "urgentie": 38,
    "naam": 40,
    "ordernummer": 40
   },
   "controleset": {
    "totaal": 12,
    "categorie": 7,
    "urgentie": 6,
    "naam": 11,
    "ordernummer": 12
   }
  }
 },
 "berichten": [
  {
   "id": 1,
   "kanaal": "email",
   "ontvangen": "2026-11-16T07:12",
   "afzender": "Ria van den Heuvel",
   "contact": "ria.vandenheuvel@voorbeeld.example",
   "onderwerp": "Ketel doet het niet meer - foutcode E04",
   "tekst": "Goedemorgen,\n\nSinds vanochtend geeft onze cv-ketel foutcode E04 en hebben we geen verwarming en geen warm water. We hebben al gereset maar dat helpt niet. Mijn man is net geopereerd en zit thuis, dus het is echt te koud voor hem. Kan er vandaag nog iemand komen? We hebben een onderhoudscontract (opdrachtnummer ZK-41872).\n\nMet vriendelijke groet,\nRia van den Heuvel\nMarkhoven",
   "categorie": "storing",
   "urgentie": "hoog",
   "gegevens": {
    "naam": "Ria van den Heuvel",
    "ordernummer": "ZK-41872",
    "datum": "vanochtend"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'foutcode', 'geen verwarming', 'geen warm water', 'doet het niet'. Urgentie hoog door: 'vandaag nog', 'geen verwarming', 'geen warm water', 'foutcode'.",
   "actie": "Vandaag een monteur inplannen en de klant bellen met een tijdvak. Opdracht ZK-41872 erbij pakken en garantie of contract controleren. Let op: het bericht lijkt ook te gaan over: Onderhoudscontract.",
   "concept": "Beste Ria van den Heuvel,\n\nWat vervelend dat u zonder verwarming of warm water zit. We behandelen de melding met voorrang: een collega van de planning belt u vandaag om zo snel mogelijk een monteur in te plannen.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 2,
   "kanaal": "whatsapp",
   "ontvangen": "2026-11-16T07:40",
   "afzender": "Henk",
   "contact": "WhatsApp-nummer (fictief)",
   "onderwerp": "",
   "tekst": "Goeiemorgen, Henk Verbeek hier van de Dorpsstraat. Er lekt water onder de ketel vandaan, heb er een emmer onder gezet. Kunnen jullie snel komen kijken??",
   "categorie": "storing",
   "urgentie": "hoog",
   "gegevens": {
    "naam": "Henk Verbeek",
    "ordernummer": null,
    "datum": null
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'lekt'. Urgentie hoog door: 'lekt'.",
   "actie": "Vandaag een monteur inplannen en de klant bellen met een tijdvak. Klantgegevens opzoeken en garantie of contract controleren.",
   "concept": "Hallo Henk, wat vervelend, zo'n lekkage. Goed dat het water wordt opgevangen. Draai als dat kan ook de kraan dicht. We behandelen de melding met voorrang: een collega van de planning belt je vandaag om zo snel mogelijk een monteur in te plannen.\n\nGroet, klantenservice Zuiderkroon",
   "bron": "regels"
  },
  {
   "id": 3,
   "kanaal": "formulier",
   "ontvangen": "2026-11-16T08:05",
   "afzender": "Sanne Kuipers",
   "contact": "s.kuipers@voorbeeld.example",
   "onderwerp": "Offerte warmtepomp",
   "tekst": "Wij willen graag een offerte voor een hybride warmtepomp. Tussenwoning uit 1994, nu een cv-ketel van 12 jaar oud, vloerverwarming beneden. Kunnen jullie langskomen voor een opname? Liefst op een vrijdag.",
   "categorie": "offerte",
   "urgentie": "normaal",
   "gegevens": {
    "naam": "Sanne Kuipers",
    "ordernummer": null,
    "datum": "vrijdag"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'offerte', 'opname'. Urgentie normaal: standaard voor deze categorie.",
   "actie": "Aanvraag doorzetten naar de adviseur en een opname ter plaatse inplannen.",
   "concept": "Beste Sanne Kuipers,\n\nBedankt voor de aanvraag. Voor een passende offerte komt onze adviseur graag eerst kijken. We bellen u deze week om een afspraak voor een opname te maken.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 4,
   "kanaal": "email",
   "ontvangen": "2026-11-16T08:31",
   "afzender": "Peter Jansen",
   "contact": "peter.jansen@voorbeeld.example",
   "onderwerp": "Factuur F2026-1187 klopt niet",
   "tekst": "Beste,\n\nOp factuur F2026-1187 staan voorrijkosten van € 45, maar ik heb een onderhoudscontract waarbij voorrijkosten zijn inbegrepen. Kunt u de factuur aanpassen? Ik wacht met betalen tot ik een gecorrigeerde factuur heb.\n\nGroet,\nPeter Jansen",
   "categorie": "factuur",
   "urgentie": "normaal",
   "gegevens": {
    "naam": "Peter Jansen",
    "ordernummer": "F2026-1187",
    "datum": null
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'factuur', 'betalen', 'voorrijkosten'. Urgentie normaal: standaard voor deze categorie.",
   "actie": "Factuur controleren bij factuur F2026-1187. Heeft de klant gelijk: creditnota en nieuwe factuur laten maken door de administratie. Let op: het bericht lijkt ook te gaan over: Onderhoudscontract.",
   "concept": "Beste Peter Jansen,\n\nBedankt voor het bericht. We kijken de factuur zorgvuldig na. U hoort binnen drie werkdagen van ons en hoeft tot die tijd niets te betalen.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 5,
   "kanaal": "whatsapp",
   "ontvangen": "2026-11-16T08:47",
   "afzender": "Fatima El Amrani",
   "contact": "WhatsApp-nummer (fictief)",
   "onderwerp": "",
   "tekst": "Hoi, de monteur zou donderdag 19 november komen voor het onderhoud maar ik moet dan werken. Kan het ook op vrijdag 20 november in de ochtend? Opdracht ZK-42015. Groetjes Fatima El Amrani",
   "categorie": "afspraak",
   "urgentie": "normaal",
   "gegevens": {
    "naam": "Fatima El Amrani",
    "ordernummer": "ZK-42015",
    "datum": "19 november"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'monteur zou', 'kan het ook op'. Urgentie normaal: standaard voor deze categorie.",
   "actie": "Bestaande afspraak opzoeken bij opdracht ZK-42015 en verzetten volgens de wens van de klant. Daarna de nieuwe afspraak bevestigen.",
   "concept": "Hallo Fatima, geen probleem, we passen de afspraak graag aan. We kijken in de planning wat er mogelijk is. Je ontvangt vandaag nog een bevestiging van het nieuwe moment.\n\nGroet, klantenservice Zuiderkroon",
   "bron": "regels"
  },
  {
   "id": 6,
   "kanaal": "email",
   "ontvangen": "2026-11-16T09:02",
   "afzender": "Wim de Bruijn",
   "contact": "w.debruijn@voorbeeld.example",
   "onderwerp": "Klacht over monteur",
   "tekst": "Geachte heer/mevrouw,\n\nVorige week dinsdag is uw monteur bij ons geweest voor de vervanging van het expansievat (opdracht ZK-41790). Hij kwam anderhalf uur te laat zonder te bellen en heeft de berging vies achtergelaten, met modderige voetstappen en verpakkingsmateriaal. Ik vind dit niet netjes voor een bedrijf waar we al jaren klant zijn. Graag hoor ik hoe u dit oplost.\n\nHoogachtend,\nW. de Bruijn",
   "categorie": "klacht",
   "urgentie": "normaal",
   "gegevens": {
    "naam": "Wim de Bruijn",
    "ordernummer": "ZK-41790",
    "datum": "vorige week dinsdag"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'klacht', 'niet netjes', 'te laat', 'vies achtergelaten'. Urgentie normaal: standaard voor deze categorie.",
   "actie": "Klacht vastleggen bij opdracht ZK-41790 en doorzetten naar de leidinggevende. Klant binnen twee werkdagen laten terugbellen.",
   "concept": "Beste Wim de Bruijn,\n\nDank voor het bericht, en onze excuses. Dit is niet hoe wij willen werken. We hebben de klacht vastgelegd bij opdracht ZK-41790 en doorgezet naar onze leidinggevende. Die belt u binnen twee werkdagen om dit persoonlijk te bespreken.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 7,
   "kanaal": "formulier",
   "ontvangen": "2026-11-16T09:20",
   "afzender": "Lotte Vermeulen",
   "contact": "lotte.vermeulen@voorbeeld.example",
   "onderwerp": "Onderhoudscontract afsluiten",
   "tekst": "Wat kost een onderhoudscontract voor een cv-ketel van 6 jaar oud? En zit daar ook storingsdienst bij in het weekend?",
   "categorie": "contract",
   "urgentie": "laag",
   "gegevens": {
    "naam": "Lotte Vermeulen",
    "ordernummer": null,
    "datum": null
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'onderhoudscontract', 'contract'. Urgentie laag: standaard voor deze categorie.",
   "actie": "Overzicht van de onderhoudscontracten en tarieven sturen en aanbieden om het contract af te sluiten.",
   "concept": "Beste Lotte Vermeulen,\n\nBedankt voor de interesse. We sturen u een overzicht van onze onderhoudscontracten, met de tarieven en wat er is inbegrepen.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 8,
   "kanaal": "whatsapp",
   "ontvangen": "2026-11-16T09:41",
   "afzender": "Joost",
   "contact": "WhatsApp-nummer (fictief)",
   "onderwerp": "",
   "tekst": "Werken jullie ook op zaterdag? Wil de airco laten nakijken maar ben doordeweeks niet thuis. Joost",
   "categorie": "vraag",
   "urgentie": "laag",
   "gegevens": {
    "naam": "Joost",
    "ordernummer": null,
    "datum": "zaterdag"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'werken jullie'. Urgentie laag: standaard voor deze categorie.",
   "actie": "Vraag inhoudelijk laten beantwoorden door een collega met vakkennis. Het concept is alleen een ontvangstbevestiging: de vaste regels kunnen de vraag zelf niet beantwoorden.",
   "concept": "Hallo Joost, bedankt voor de vraag. Een collega zoekt dit uit. Je ontvangt uiterlijk de volgende werkdag een inhoudelijk antwoord.\n\nGroet, klantenservice Zuiderkroon",
   "bron": "regels"
  },
  {
   "id": 9,
   "kanaal": "email",
   "ontvangen": "2026-11-16T10:05",
   "afzender": "Anouk Smits",
   "contact": "anouk.smits@voorbeeld.example",
   "onderwerp": "Geen warm water sinds gisteren",
   "tekst": "Hallo,\n\nSinds gisteravond hebben wij geen warm water meer, de verwarming doet het nog wel. De ketel is in maart door jullie geplaatst (opdracht ZK-40233), dus ik neem aan dat dit onder de garantie valt. Wanneer kan er iemand komen? Wij hebben twee kleine kinderen, dus graag snel.\n\nGroeten,\nAnouk Smits",
   "categorie": "storing",
   "urgentie": "hoog",
   "gegevens": {
    "naam": "Anouk Smits",
    "ordernummer": "ZK-40233",
    "datum": "gisteravond"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'geen warm water'. Urgentie hoog door: 'geen warm water'.",
   "actie": "Vandaag een monteur inplannen en de klant bellen met een tijdvak. Opdracht ZK-40233 erbij pakken en garantie of contract controleren.",
   "concept": "Beste Anouk Smits,\n\nWat vervelend dat u zonder verwarming of warm water zit. We behandelen de melding met voorrang: een collega van de planning belt u vandaag om zo snel mogelijk een monteur in te plannen.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 10,
   "kanaal": "email",
   "ontvangen": "2026-11-16T10:30",
   "afzender": "Karin Hendriks",
   "contact": "administratie@voorbeeld.example",
   "onderwerp": "Betalingsherinnering onterecht?",
   "tekst": "Goedemiddag,\n\nWij ontvingen een betalingsherinnering voor factuur F2026-1102, maar deze is op 3 november al betaald. Kunt u dit nakijken? Bijgaand het betaalbewijs.\n\nMet vriendelijke groet,\nKarin Hendriks\nAdministratie van een bakkerij in Markhoven",
   "categorie": "factuur",
   "urgentie": "normaal",
   "gegevens": {
    "naam": "Karin Hendriks",
    "ordernummer": "F2026-1102",
    "datum": "3 november"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'factuur', 'betalingsherinnering', 'betaald'. Urgentie normaal: standaard voor deze categorie.",
   "actie": "Betaling opzoeken bij factuur F2026-1102 en de herinnering intrekken als de betaling binnen is.",
   "concept": "Beste Karin Hendriks,\n\nWe zoeken de betaling op in onze administratie. Is die binnen, dan trekken we de herinnering in. U krijgt hierover binnen twee werkdagen bericht.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 11,
   "kanaal": "whatsapp",
   "ontvangen": "2026-11-16T10:52",
   "afzender": "Daan",
   "contact": "WhatsApp-nummer (fictief)",
   "onderwerp": "",
   "tekst": "Hi! Wij hebben vorige maand een offerte gekregen voor 2 airco's boven (offertenr ZK-41533). Is die prijs nog geldig? En hoe lang is de levertijd nu? Gr Daan Willems",
   "categorie": "offerte",
   "urgentie": "normaal",
   "gegevens": {
    "naam": "Daan Willems",
    "ordernummer": "ZK-41533",
    "datum": "vorige maand"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'offerte', 'levertijd'. Urgentie normaal: standaard voor deze categorie.",
   "actie": "Bestaande offerte opzoeken bij opdracht ZK-41533, de geldigheid controleren en de actuele levertijd navragen.",
   "concept": "Hallo Daan, we zoeken de offerte erbij. Je hoort vandaag van ons of de prijs nog geldt en wat de actuele levertijd is.\n\nGroet, klantenservice Zuiderkroon",
   "bron": "regels"
  },
  {
   "id": 12,
   "kanaal": "formulier",
   "ontvangen": "2026-11-16T11:15",
   "afzender": "Marieke Bos",
   "contact": "marieke.bos@voorbeeld.example",
   "onderwerp": "Afspraak maken ketelonderhoud",
   "tekst": "Graag wil ik een afspraak maken voor de jaarlijkse onderhoudsbeurt van mijn cv-ketel. Ik ben op maandag en woensdag thuis. Bij voorkeur in december.",
   "categorie": "afspraak",
   "urgentie": "normaal",
   "gegevens": {
    "naam": "Marieke Bos",
    "ordernummer": null,
    "datum": "maandag"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'afspraak', 'onderhoudsbeurt'. Urgentie normaal: standaard voor deze categorie.",
   "actie": "Nieuwe afspraak inplannen en bevestigen. Zo nodig eerst het adres vragen.",
   "concept": "Beste Marieke Bos,\n\nDat plannen we graag in. U ontvangt deze week een voorstel voor een datum en tijdvak. Past dat niet, dan zoeken we samen een ander moment.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 13,
   "kanaal": "email",
   "ontvangen": "2026-11-16T11:48",
   "afzender": "Gerard Pols",
   "contact": "g.pols@voorbeeld.example",
   "onderwerp": "Radiatoren worden niet warm boven",
   "tekst": "Beste mensen,\n\nDe radiatoren op de bovenverdieping worden sinds een paar dagen maar lauw, beneden is het prima. Ontluchten heb ik al gedaan. Het heeft geen haast, maar ik wil er wel graag iemand naar laten kijken.\n\nGroet,\nGerard Pols",
   "categorie": "storing",
   "urgentie": "normaal",
   "gegevens": {
    "naam": "Gerard Pols",
    "ordernummer": null,
    "datum": null
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'niet warm', 'lauw'. Urgentie normaal door: 'geen haast'.",
   "actie": "Afspraak voor een monteur inplannen binnen een week. Klantgegevens opzoeken en garantie of contract controleren.",
   "concept": "Beste Gerard Pols,\n\nVervelend dat dit niet goed werkt. We laten er graag een monteur naar kijken. U ontvangt deze week een voorstel voor een afspraak.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 14,
   "kanaal": "whatsapp",
   "ontvangen": "2026-11-16T12:10",
   "afzender": "Esra Yilmaz",
   "contact": "WhatsApp-nummer (fictief)",
   "onderwerp": "",
   "tekst": "Goedemiddag, ik heb op 12 november gebeld over de kapotte thermostaat en er zou teruggebeld worden. Nog steeds niks gehoord. Dit is al de tweede keer dat ik moet nabellen, vind ik echt niet kunnen. Esra Yilmaz, opdracht ZK-41960",
   "categorie": "klacht",
   "urgentie": "hoog",
   "gegevens": {
    "naam": "Esra Yilmaz",
    "ordernummer": "ZK-41960",
    "datum": "12 november"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'niet kunnen', 'tweede keer', 'nog steeds niks'. Urgentie hoog door: 'tweede keer'.",
   "actie": "Vandaag laten terugbellen door de leidinggevende: de klant is zeer ontevreden. Klacht vastleggen bij opdracht ZK-41960. Openstaande facturen aanhouden tot de klacht is besproken.",
   "concept": "Hallo Esra, dank voor het bericht, en onze excuses. Dit is niet hoe wij willen werken. We hebben de klacht vastgelegd bij opdracht ZK-41960 en doorgezet naar onze leidinggevende. Die belt je vandaag nog om dit persoonlijk te bespreken.\n\nGroet, klantenservice Zuiderkroon",
   "bron": "regels"
  },
  {
   "id": 15,
   "kanaal": "email",
   "ontvangen": "2026-11-16T12:35",
   "afzender": "Tom van Rijn",
   "contact": "tomvanrijn@voorbeeld.example",
   "onderwerp": "Offerte badkamer renovatie",
   "tekst": "Hallo,\n\nWij willen onze badkamer laten vernieuwen: inloopdouche, nieuw toilet en een dubbele wastafel. De ruimte is ongeveer 2 bij 3 meter. Doen jullie dit soort werk, en zo ja, kunnen jullie een offerte maken? Foto's stuur ik graag na.\n\nMvg,\nTom van Rijn",
   "categorie": "offerte",
   "urgentie": "normaal",
   "gegevens": {
    "naam": "Tom van Rijn",
    "ordernummer": null,
    "datum": null
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'offerte'. Urgentie normaal: standaard voor deze categorie.",
   "actie": "Aanvraag doorzetten naar de adviseur en een opname ter plaatse inplannen.",
   "concept": "Beste Tom van Rijn,\n\nBedankt voor de aanvraag. Voor een passende offerte komt onze adviseur graag eerst kijken. We bellen u deze week om een afspraak voor een opname te maken.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 16,
   "kanaal": "formulier",
   "ontvangen": "2026-11-16T13:02",
   "afzender": "Ingrid Mertens",
   "contact": "ingrid.mertens@voorbeeld.example",
   "onderwerp": "Adreswijziging",
   "tekst": "Wij verhuizen per 1 december naar de Lindelaan in Markhoven. Kunnen jullie het onderhoudscontract overzetten naar het nieuwe adres? Daar hangt een andere ketel.",
   "categorie": "contract",
   "urgentie": "laag",
   "gegevens": {
    "naam": "Ingrid Mertens",
    "ordernummer": null,
    "datum": "1 december"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'onderhoudscontract', 'contract', 'overzetten'. Urgentie laag: standaard voor deze categorie.",
   "actie": "Contract opzoeken, ontbrekende gegevens opvragen (adres, merk en type toestel) en de wijziging verwerken.",
   "concept": "Beste Ingrid Mertens,\n\nDat passen we graag aan. Om het contract te wijzigen hebben we het adres en het merk en type van het toestel nodig. Stuur die gegevens gerust mee in een antwoord op dit bericht, dan volgt daarna een bevestiging.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 17,
   "kanaal": "whatsapp",
   "ontvangen": "2026-11-16T13:30",
   "afzender": "Onbekend nummer",
   "contact": "WhatsApp-nummer (fictief)",
   "onderwerp": "",
   "tekst": "Hallo, hoe laat komt de monteur vandaag? Er was gezegd tussen 12 en 2 maar het is nu half 2 en ik moet om 3 uur weg. Mvg Bram de Groot",
   "categorie": "afspraak",
   "urgentie": "hoog",
   "gegevens": {
    "naam": "Bram de Groot",
    "ordernummer": null,
    "datum": "vandaag"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'hoe laat komt'. Urgentie hoog door: 'vandaag'.",
   "actie": "Nu de monteur of de planning bellen voor de verwachte aankomsttijd en de klant direct informeren.",
   "concept": "Hallo Bram, excuses voor het wachten. We vragen nu bij de monteur na hoe laat hij er is en laten het je zo snel mogelijk weten.\n\nGroet, klantenservice Zuiderkroon",
   "bron": "regels"
  },
  {
   "id": 18,
   "kanaal": "email",
   "ontvangen": "2026-11-16T14:05",
   "afzender": "Nicole Aarts",
   "contact": "nicole.aarts@voorbeeld.example",
   "onderwerp": "Factuur kwijt",
   "tekst": "Goedemiddag,\n\nVoor de belastingaangifte heb ik een kopie nodig van de factuur van de warmtepomp die jullie in mei hebben geplaatst. Opdrachtnummer is ZK-40688. Kunt u die mailen?\n\nDank,\nNicole Aarts",
   "categorie": "factuur",
   "urgentie": "laag",
   "gegevens": {
    "naam": "Nicole Aarts",
    "ordernummer": "ZK-40688",
    "datum": "mei"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'factuur'. Urgentie laag door: 'kopie'.",
   "actie": "Factuur opzoeken bij opdracht ZK-40688 en een kopie (pdf) naar de klant sturen.",
   "concept": "Beste Nicole Aarts,\n\nWe zoeken de factuur op en sturen u een kopie per e-mail.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 19,
   "kanaal": "email",
   "ontvangen": "2026-11-16T14:40",
   "afzender": "Team Online Topscore",
   "contact": "info@topscore-marketing.example",
   "onderwerp": "Meer klanten via internet?",
   "tekst": "Beste ondernemer,\n\nWij zagen dat uw website niet op pagina 1 van de zoekresultaten staat. Voor slechts € 99 per maand garanderen wij een toppositie. Reageer vandaag nog voor een gratis scan!\n\nTeam Online Topscore",
   "categorie": "overig",
   "urgentie": "laag",
   "gegevens": {
    "naam": null,
    "ordernummer": null,
    "datum": "vandaag"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'toppositie', 'gratis scan', 'beste ondernemer'. Urgentie laag: standaard voor deze categorie.",
   "actie": "Geen antwoord nodig. Archiveren: dit lijkt reclame of geen klantvraag.",
   "concept": "",
   "bron": "regels"
  },
  {
   "id": 20,
   "kanaal": "whatsapp",
   "ontvangen": "2026-11-16T15:12",
   "afzender": "Mevr. Koster",
   "contact": "WhatsApp-nummer (fictief)",
   "onderwerp": "",
   "tekst": "Dag, ik ruik soms een gaslucht bij de ketel in de bijkeuken. Niet de hele tijd maar wel vaker de laatste dagen. Moet ik me zorgen maken? Mevr. Koster",
   "categorie": "storing",
   "urgentie": "hoog",
   "gegevens": {
    "naam": "Mevr. Koster",
    "ordernummer": null,
    "datum": null
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'gaslucht'. Urgentie hoog door: 'gaslucht'.",
   "actie": "VEILIGHEID: klant nu bellen, niet alleen schriftelijk antwoorden. Laten ventileren, geen vuur of schakelaars, gaskraan dicht en 0800-9009 noemen. Vandaag een monteur sturen.",
   "concept": "Dag mevrouw Koster, een gaslucht nemen we altijd serieus. Zet ramen en deuren open, gebruik geen vuur en geen lichtschakelaars in de buurt van de ketel en draai als het kan de gaskraan dicht. Bij een sterke gaslucht: ga naar buiten en bel 0800-9009 (Nationaal Storingsnummer Gas en Stroom, gratis). Wij bellen u nu direct om vandaag een monteur te sturen.\n\nGroet, klantenservice Zuiderkroon",
   "bron": "regels"
  },
  {
   "id": 21,
   "kanaal": "email",
   "ontvangen": "2026-11-16T15:48",
   "afzender": "Rob Claessens",
   "contact": "rob.claessens@voorbeeld.example",
   "onderwerp": "Vloerverwarming uitbreiden",
   "tekst": "Beste,\n\nWij hebben beneden vloerverwarming en willen dit uitbreiden naar de nieuwe aanbouw (ca. 18 m2). Kunnen jullie daarvoor een prijsopgave doen? De aannemer stort de vloer in de week van 7 december, dus het moet daarvoor gebeuren.\n\nMet vriendelijke groet,\nRob Claessens",
   "categorie": "offerte",
   "urgentie": "normaal",
   "gegevens": {
    "naam": "Rob Claessens",
    "ordernummer": null,
    "datum": "7 december"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'prijsopgave'. Urgentie normaal: standaard voor deze categorie.",
   "actie": "Aanvraag doorzetten naar de adviseur en een opname ter plaatse inplannen.",
   "concept": "Beste Rob Claessens,\n\nBedankt voor de aanvraag. Voor een passende offerte komt onze adviseur graag eerst kijken. We bellen u deze week om een afspraak voor een opname te maken.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 22,
   "kanaal": "formulier",
   "ontvangen": "2026-11-16T16:20",
   "afzender": "Yvonne Dekkers",
   "contact": "y.dekkers@voorbeeld.example",
   "onderwerp": "Afspraak verzetten",
   "tekst": "Mijn afspraak van woensdag 18 november (ZK-42051) kan helaas niet doorgaan, ik lig in het ziekenhuis. Kan dit naar de week erna?",
   "categorie": "afspraak",
   "urgentie": "normaal",
   "gegevens": {
    "naam": "Yvonne Dekkers",
    "ordernummer": "ZK-42051",
    "datum": "18 november"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'afspraak', 'verzetten'. Urgentie normaal: standaard voor deze categorie.",
   "actie": "Bestaande afspraak opzoeken bij opdracht ZK-42051 en verzetten volgens de wens van de klant. Daarna de nieuwe afspraak bevestigen.",
   "concept": "Beste Yvonne Dekkers,\n\nGeen probleem, we passen de afspraak graag aan. We kijken in de planning wat er mogelijk is. U ontvangt vandaag nog een bevestiging van het nieuwe moment.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 23,
   "kanaal": "whatsapp",
   "ontvangen": "2026-11-16T17:05",
   "afzender": "Kees",
   "contact": "WhatsApp-nummer (fictief)",
   "onderwerp": "",
   "tekst": "Top service vanmiddag van jullie monteur, binnen een uur was de lekkage verholpen. Complimenten! Kees Franken",
   "categorie": "overig",
   "urgentie": "laag",
   "gegevens": {
    "naam": "Kees Franken",
    "ordernummer": null,
    "datum": "vanmiddag"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'complimenten', 'top service'. Urgentie laag: standaard voor deze categorie.",
   "actie": "Compliment doorgeven aan de monteur en de klant kort bedanken.",
   "concept": "Hallo Kees, dank voor het compliment, wat leuk om te horen! We geven het door aan de monteur.\n\nGroet, klantenservice Zuiderkroon",
   "bron": "regels"
  },
  {
   "id": 24,
   "kanaal": "email",
   "ontvangen": "2026-11-16T18:22",
   "afzender": "Linda Hoekstra",
   "contact": "linda.hoekstra@voorbeeld.example",
   "onderwerp": "Opzeggen onderhoudscontract",
   "tekst": "Geachte heer, mevrouw,\n\nHierbij wil ik mijn onderhoudscontract opzeggen per 1 januari 2027. Wij stappen over op stadsverwarming en de ketel wordt verwijderd. Graag een bevestiging. Contractnummer ZK-38877.\n\nMet vriendelijke groet,\nLinda Hoekstra",
   "categorie": "contract",
   "urgentie": "normaal",
   "gegevens": {
    "naam": "Linda Hoekstra",
    "ordernummer": "ZK-38877",
    "datum": "1 januari 2027"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'onderhoudscontract', 'contract', 'opzeggen', 'contractnummer'. Urgentie normaal door: 'opzeg'.",
   "actie": "Opzegtermijn controleren bij opdracht ZK-38877, het contract beëindigen en schriftelijk bevestigen.",
   "concept": "Beste Linda Hoekstra,\n\nWe hebben de opzegging ontvangen en verwerken die in onze administratie. U ontvangt binnen vijf werkdagen een schriftelijke bevestiging.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 25,
   "kanaal": "whatsapp",
   "ontvangen": "2026-11-16T19:45",
   "afzender": "Mo",
   "contact": "WhatsApp-nummer (fictief)",
   "onderwerp": "",
   "tekst": "Ketel maakt sinds vanavond een hard tikkend geluid en de druk staat op 0,4. Kan ik m nog aan laten staan vannacht? Mo Bouzid",
   "categorie": "storing",
   "urgentie": "hoog",
   "gegevens": {
    "naam": "Mo Bouzid",
    "ordernummer": null,
    "datum": "vanavond"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'tikkend'. Urgentie hoog door: 'lage ketel druk'.",
   "actie": "Vandaag een monteur inplannen en de klant bellen met een tijdvak. Klantgegevens opzoeken en garantie of contract controleren.",
   "concept": "Hallo Mo, vervelend dat dit niet goed werkt. We behandelen de melding met voorrang: een collega van de planning belt je vandaag om zo snel mogelijk een monteur in te plannen.\n\nGroet, klantenservice Zuiderkroon",
   "bron": "regels"
  },
  {
   "id": 26,
   "kanaal": "email",
   "ontvangen": "2026-11-16T21:10",
   "afzender": "Hans Wouters",
   "contact": "hans.wouters@voorbeeld.example",
   "onderwerp": "Tweede keer zelfde storing - ik ben er klaar mee",
   "tekst": "Beste klantenservice,\n\nOp 4 november is uw monteur geweest voor een storing aan onze warmtepomp (ZK-41655). Hij zou het hebben opgelost, maar gisteren viel hij weer uit met dezelfde melding. Ik heb wel een factuur van € 189 gekregen. Ik ga niet nog eens betalen voor een reparatie die niet gewerkt heeft. Als dit niet netjes wordt opgelost zeg ik het onderhoudscontract op.\n\nHans Wouters",
   "categorie": "klacht",
   "urgentie": "hoog",
   "gegevens": {
    "naam": "Hans Wouters",
    "ordernummer": "ZK-41655",
    "datum": "4 november"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'niet netjes', 'klaar mee', 'tweede keer'. Urgentie hoog door: 'tweede keer', 'klaar mee', 'zeg ik'.",
   "actie": "Vandaag laten terugbellen door de leidinggevende: de klant is zeer ontevreden. Klacht vastleggen bij opdracht ZK-41655. Openstaande facturen aanhouden tot de klacht is besproken. Let op: het bericht lijkt ook te gaan over: Factuur en betaling.",
   "concept": "Beste Hans Wouters,\n\nDank voor het bericht, en onze excuses. Dit is niet hoe wij willen werken. We hebben de klacht vastgelegd bij opdracht ZK-41655 en doorgezet naar onze leidinggevende. Die belt u vandaag nog om dit persoonlijk te bespreken.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 27,
   "kanaal": "formulier",
   "ontvangen": "2026-11-17T06:55",
   "afzender": "Petra Lambregts",
   "contact": "petra.lambregts@voorbeeld.example",
   "onderwerp": "Geen verwarming",
   "tekst": "Verwarming is vannacht uitgevallen. Display van de ketel is helemaal zwart, ook na stekker eruit en erin. Het is 15 graden in huis. Wij zijn de hele dag thuis. Telefonisch bereikbaar.",
   "categorie": "storing",
   "urgentie": "hoog",
   "gegevens": {
    "naam": "Petra Lambregts",
    "ordernummer": null,
    "datum": "vannacht"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'geen verwarming', 'uitgevallen'. Urgentie hoog door: 'geen verwarming', 'uitgevallen'.",
   "actie": "Vandaag een monteur inplannen en de klant bellen met een tijdvak. Klantgegevens opzoeken en garantie of contract controleren.",
   "concept": "Beste Petra Lambregts,\n\nWat vervelend dat u zonder verwarming of warm water zit. We behandelen de melding met voorrang: een collega van de planning belt u vandaag om zo snel mogelijk een monteur in te plannen.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 28,
   "kanaal": "email",
   "ontvangen": "2026-11-17T07:15",
   "afzender": "Bas Hermans",
   "contact": "bas.hermans@voorbeeld.example",
   "onderwerp": "Vraag over subsidie warmtepomp",
   "tekst": "Hoi,\n\nIk overweeg een warmtepomp en las dat er subsidie is. Regelen jullie de aanvraag daarvan, of moet ik dat zelf doen? En weten jullie hoeveel het ongeveer scheelt?\n\nGroet,\nBas Hermans",
   "categorie": "vraag",
   "urgentie": "laag",
   "gegevens": {
    "naam": "Bas Hermans",
    "ordernummer": null,
    "datum": null
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'subsidie'. Urgentie laag: standaard voor deze categorie.",
   "actie": "Vraag inhoudelijk laten beantwoorden door een collega met vakkennis. Het concept is alleen een ontvangstbevestiging: de vaste regels kunnen de vraag zelf niet beantwoorden.",
   "concept": "Beste Bas Hermans,\n\nBedankt voor de vraag. Een collega zoekt dit uit. U ontvangt uiterlijk de volgende werkdag een inhoudelijk antwoord.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 29,
   "kanaal": "whatsapp",
   "ontvangen": "2026-11-17T07:32",
   "afzender": "Sophie",
   "contact": "WhatsApp-nummer (fictief)",
   "onderwerp": "",
   "tekst": "Goedemorgen! Kan de monteur morgen iets later komen dan 8 uur? Moet eerst de kinderen naar school brengen, vanaf kwart voor 9 ben ik thuis. Sophie Meijer",
   "categorie": "afspraak",
   "urgentie": "normaal",
   "gegevens": {
    "naam": "Sophie Meijer",
    "ordernummer": null,
    "datum": "morgen"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'later komen'. Urgentie normaal: standaard voor deze categorie.",
   "actie": "Bestaande afspraak opzoeken en verzetten volgens de wens van de klant. Daarna de nieuwe afspraak bevestigen.",
   "concept": "Hallo Sophie, geen probleem, we passen de afspraak graag aan. We kijken in de planning wat er mogelijk is. Je ontvangt vandaag nog een bevestiging van het nieuwe moment.\n\nGroet, klantenservice Zuiderkroon",
   "bron": "regels"
  },
  {
   "id": 30,
   "kanaal": "email",
   "ontvangen": "2026-11-17T07:50",
   "afzender": "Jeroen Timmers",
   "contact": "jeroen.timmers@voorbeeld.example",
   "onderwerp": "Betalingsregeling",
   "tekst": "Geachte heer/mevrouw,\n\nIk heb factuur F2026-1203 ontvangen van € 1.480 voor de nieuwe ketel. Door omstandigheden lukt het mij niet dit in één keer te betalen. Is het mogelijk om in drie termijnen te betalen?\n\nMet vriendelijke groet,\nJeroen Timmers",
   "categorie": "factuur",
   "urgentie": "normaal",
   "gegevens": {
    "naam": "Jeroen Timmers",
    "ordernummer": "F2026-1203",
    "datum": null
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'factuur', 'betalen', 'termijnen', 'betalingsregeling'. Urgentie normaal: standaard voor deze categorie.",
   "actie": "Verzoek om een betalingsregeling bij factuur F2026-1203 voorleggen aan de administratie. Alleen de administratie mag een regeling toezeggen.",
   "concept": "Beste Jeroen Timmers,\n\nBedankt voor het tijdig melden. We leggen het verzoek voor aan onze administratie. U ontvangt binnen drie werkdagen een voorstel.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 31,
   "kanaal": "whatsapp",
   "ontvangen": "2026-11-17T08:03",
   "afzender": "Onbekend nummer",
   "contact": "WhatsApp-nummer (fictief)",
   "onderwerp": "",
   "tekst": "wat kost een nieuwe ketel ongeveer incl plaatsen?",
   "categorie": "offerte",
   "urgentie": "normaal",
   "gegevens": {
    "naam": null,
    "ordernummer": null,
    "datum": null
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'wat kost', 'nieuwe ketel'. Urgentie normaal: standaard voor deze categorie.",
   "actie": "Naam, adres en situatie opvragen. Geen prijs noemen zonder gegevens.",
   "concept": "Hallo, bedankt voor het bericht. De prijs hangt af van de situatie ter plaatse. Stuur gerust een naam, adres en een korte omschrijving, dan maken we een vrijblijvende prijsopgave.\n\nGroet, klantenservice Zuiderkroon",
   "bron": "regels"
  },
  {
   "id": 32,
   "kanaal": "formulier",
   "ontvangen": "2026-11-17T08:10",
   "afzender": "Thea van Loon",
   "contact": "thea.vanloon@voorbeeld.example",
   "onderwerp": "Garantie kraan",
   "tekst": "In juni hebben jullie een nieuwe keukenkraan geplaatst (ZK-40912). Die druppelt nu al. Valt dit onder garantie?",
   "categorie": "storing",
   "urgentie": "normaal",
   "gegevens": {
    "naam": "Thea van Loon",
    "ordernummer": "ZK-40912",
    "datum": "juni"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'druppelt'. Urgentie normaal: standaard voor deze categorie.",
   "actie": "Afspraak voor een monteur inplannen binnen een week. Opdracht ZK-40912 erbij pakken en garantie of contract controleren.",
   "concept": "Beste Thea van Loon,\n\nVervelend dat dit niet goed werkt. We laten er graag een monteur naar kijken. U ontvangt deze week een voorstel voor een afspraak.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 33,
   "kanaal": "email",
   "ontvangen": "2026-11-17T08:14",
   "afzender": "Erik Maas",
   "contact": "erik.maas@voorbeeld.example",
   "onderwerp": "Airco onderhoud + extra unit",
   "tekst": "Goedemorgen,\n\nTwee vragen: 1) kunnen jullie de airco's bij ons op kantoor weer onderhouden, net als vorig jaar? 2) We willen een extra unit in de vergaderruimte, kunnen jullie daar een offerte voor maken?\n\nGroet,\nErik Maas",
   "categorie": "offerte",
   "urgentie": "normaal",
   "gegevens": {
    "naam": "Erik Maas",
    "ordernummer": null,
    "datum": null
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'offerte'. Urgentie normaal: standaard voor deze categorie.",
   "actie": "Aanvraag doorzetten naar de adviseur en een opname ter plaatse inplannen. Let op: het bericht bevat meerdere vragen. Controleer of het antwoord ze allemaal behandelt.",
   "concept": "Beste Erik Maas,\n\nBedankt voor de aanvraag. Voor een passende offerte komt onze adviseur graag eerst kijken. We bellen u deze week om een afspraak voor een opname te maken.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 34,
   "kanaal": "whatsapp",
   "ontvangen": "2026-11-17T08:20",
   "afzender": "Ans",
   "contact": "WhatsApp-nummer (fictief)",
   "onderwerp": "",
   "tekst": "Hallo ik krijg een factuur van 95 euro maar de monteur heeft alleen een knopje ingedrukt, was 5 min werk. Vind dit echt belachelijk. Ans Rombouts",
   "categorie": "klacht",
   "urgentie": "normaal",
   "gegevens": {
    "naam": "Ans Rombouts",
    "ordernummer": null,
    "datum": null
   },
   "onzeker": true,
   "reden": "Categorie op basis van: 'belachelijk'. Urgentie normaal: standaard voor deze categorie. Onzeker: een andere categorie scoort bijna even hoog.",
   "actie": "Klacht vastleggen en doorzetten naar de leidinggevende. Klant binnen twee werkdagen laten terugbellen. Let op: het bericht lijkt ook te gaan over: Factuur en betaling.",
   "concept": "Hallo Ans, dank voor het bericht, en onze excuses. Dit is niet hoe wij willen werken. We hebben de klacht vastgelegd en doorgezet naar onze leidinggevende. Die belt je binnen twee werkdagen om dit persoonlijk te bespreken.\n\nGroet, klantenservice Zuiderkroon",
   "bron": "regels"
  },
  {
   "id": 35,
   "kanaal": "email",
   "ontvangen": "2026-11-17T08:25",
   "afzender": "Vera Nuijten",
   "contact": "vera.nuijten@voorbeeld.example",
   "onderwerp": "Zijn jullie erkend installateur?",
   "tekst": "Beste,\n\nVoor de verzekering moet ik aantonen dat mijn gasinstallatie door een erkend installateur is gekeurd. Zijn jullie gecertificeerd en kunnen jullie zo'n keuringsrapport afgeven?\n\nMet vriendelijke groet,\nVera Nuijten",
   "categorie": "vraag",
   "urgentie": "laag",
   "gegevens": {
    "naam": "Vera Nuijten",
    "ordernummer": null,
    "datum": null
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'zijn jullie', 'gecertificeerd', 'erkend'. Urgentie laag: standaard voor deze categorie.",
   "actie": "Vraag inhoudelijk laten beantwoorden door een collega met vakkennis. Het concept is alleen een ontvangstbevestiging: de vaste regels kunnen de vraag zelf niet beantwoorden.",
   "concept": "Beste Vera Nuijten,\n\nBedankt voor de vraag. Een collega zoekt dit uit. U ontvangt uiterlijk de volgende werkdag een inhoudelijk antwoord.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 36,
   "kanaal": "formulier",
   "ontvangen": "2026-11-17T08:31",
   "afzender": "Dirk Oomen",
   "contact": "dirk.oomen@voorbeeld.example",
   "onderwerp": "Thermostaat instellen",
   "tekst": "Sinds de monteur is geweest krijg ik de klokthermostaat niet meer goed ingesteld, hij springt steeds naar 15 graden. Is er een handleiding of kan iemand even meekijken?",
   "categorie": "vraag",
   "urgentie": "laag",
   "gegevens": {
    "naam": "Dirk Oomen",
    "ordernummer": null,
    "datum": null
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'handleiding'. Urgentie laag: standaard voor deze categorie.",
   "actie": "Vraag inhoudelijk laten beantwoorden door een collega met vakkennis. Het concept is alleen een ontvangstbevestiging: de vaste regels kunnen de vraag zelf niet beantwoorden.",
   "concept": "Beste Dirk Oomen,\n\nBedankt voor de vraag. Een collega zoekt dit uit. U ontvangt uiterlijk de volgende werkdag een inhoudelijk antwoord.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 37,
   "kanaal": "whatsapp",
   "ontvangen": "2026-11-17T08:36",
   "afzender": "Naomi",
   "contact": "WhatsApp-nummer (fictief)",
   "onderwerp": "",
   "tekst": "Hoi, staat mijn afspraak voor vrijdag nog? Heb geen bevestiging gehad. Naomi Peeters, ZK-42077",
   "categorie": "afspraak",
   "urgentie": "normaal",
   "gegevens": {
    "naam": "Naomi Peeters",
    "ordernummer": "ZK-42077",
    "datum": "vrijdag"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'afspraak'. Urgentie normaal: standaard voor deze categorie.",
   "actie": "Afspraak opzoeken bij opdracht ZK-42077 en de datum en het tijdvak bevestigen.",
   "concept": "Hallo Naomi, we zoeken de afspraak op in de planning. Je ontvangt vandaag een bevestiging met de datum en het tijdvak.\n\nGroet, klantenservice Zuiderkroon",
   "bron": "regels"
  },
  {
   "id": 38,
   "kanaal": "email",
   "ontvangen": "2026-11-17T08:41",
   "afzender": "Frank Goossens",
   "contact": "frank.goossens@voorbeeld.example",
   "onderwerp": "Contract uitbreiden met warmtepomp",
   "tekst": "Hallo,\n\nWij hebben een onderhoudscontract voor de cv-ketel. Sinds kort hebben we ook een warmtepomp (niet door jullie geplaatst). Kan die bij het contract erbij en wat gaat dat kosten? Contractnummer ZK-39410.\n\nGroet,\nFrank Goossens",
   "categorie": "contract",
   "urgentie": "laag",
   "gegevens": {
    "naam": "Frank Goossens",
    "ordernummer": "ZK-39410",
    "datum": null
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'onderhoudscontract', 'contract', 'contractnummer'. Urgentie laag: standaard voor deze categorie.",
   "actie": "Contract opzoeken bij opdracht ZK-39410, ontbrekende gegevens opvragen (adres, merk en type toestel) en de wijziging verwerken.",
   "concept": "Beste Frank Goossens,\n\nDat passen we graag aan. Om het contract te wijzigen hebben we het adres en het merk en type van het toestel nodig. Stuur die gegevens gerust mee in een antwoord op dit bericht, dan volgt daarna een bevestiging.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 39,
   "kanaal": "email",
   "ontvangen": "2026-11-17T08:47",
   "afzender": "Marloes Verhagen",
   "contact": "marloes.verhagen@voorbeeld.example",
   "onderwerp": "Wateroverlast kelder!!",
   "tekst": "SPOED. Er staat een laag water in de kelder, het lijkt uit een leiding bij de waterontharder te komen die jullie in september hebben geplaatst (ZK-41344). Hoofdkraan is dicht. Ik heb al 2x gebeld maar krijg de voicemail. Bel mij a.u.b. zo snel mogelijk terug!\n\nMarloes Verhagen",
   "categorie": "storing",
   "urgentie": "hoog",
   "gegevens": {
    "naam": "Marloes Verhagen",
    "ordernummer": "ZK-41344",
    "datum": "september"
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'wateroverlast'. Urgentie hoog door: 'spoed', 'zo snel mogelijk', 'wateroverlast'.",
   "actie": "Klant kon ons telefonisch niet bereiken: nu terugbellen. Vandaag een monteur inplannen en de klant bellen met een tijdvak. Opdracht ZK-41344 erbij pakken en garantie of contract controleren.",
   "concept": "Beste Marloes Verhagen,\n\nExcuses dat we telefonisch niet bereikbaar waren. Wat vervelend, zo'n lekkage. Goed dat de kraan al dicht is. We behandelen de melding met voorrang: een collega van de planning belt u vandaag om zo snel mogelijk een monteur in te plannen.\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek",
   "bron": "regels"
  },
  {
   "id": 40,
   "kanaal": "whatsapp",
   "ontvangen": "2026-11-17T08:52",
   "afzender": "Ruud",
   "contact": "WhatsApp-nummer (fictief)",
   "onderwerp": "",
   "tekst": "Môge, wanneer hebben jullie tijd om een buitenkraan te plaatsen? Geen haast, mag ook in het voorjaar. Ruud Janssens",
   "categorie": "afspraak",
   "urgentie": "laag",
   "gegevens": {
    "naam": "Ruud Janssens",
    "ordernummer": null,
    "datum": null
   },
   "onzeker": false,
   "reden": "Categorie op basis van: 'wanneer hebben jullie tijd'. Urgentie laag door: 'geen haast'.",
   "actie": "Nieuwe afspraak inplannen en bevestigen. Zo nodig eerst het adres vragen.",
   "concept": "Hallo Ruud, dat plannen we graag in. Je ontvangt deze week een voorstel voor een datum en tijdvak. Past dat niet, dan zoeken we samen een ander moment.\n\nGroet, klantenservice Zuiderkroon",
   "bron": "regels"
  }
 ]
};
