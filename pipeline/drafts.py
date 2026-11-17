"""Suggested action and Dutch draft reply, built from fixed text blocks (no AI model).

The text blocks use placeholders so one block works for formal and informal replies:
{u} -> "u" / "je", {U} -> "U" / "Je", {uw} -> "uw" / "je", {ref} -> " bij opdracht ZK-12345" or "".
Sentences are written so the verb is the same for "u" and "je" (no "heeft u" / "heb je").
"""
import re

from . import config

# (keywords that select the block, action text, reply text). The first matching block wins;
# a block with an empty keyword tuple is the default for its category.
BLOCKS = {
    "afspraak": (
        (("hoe laat komt",),
         "Nu de monteur of de planning bellen voor de verwachte aankomsttijd en de klant direct informeren.",
         "Excuses voor het wachten. We vragen nu bij de monteur na hoe laat hij er is en laten het {u} zo snel mogelijk weten."),
        (("verzetten", "kan het ook", "later komen", "niet doorgaan", "ander moment", "andere dag"),
         "Bestaande afspraak opzoeken{ref} en verzetten volgens de wens van de klant. Daarna de nieuwe afspraak bevestigen.",
         "Geen probleem, we passen de afspraak graag aan. We kijken in de planning wat er mogelijk is. {U} ontvangt vandaag nog een bevestiging van het nieuwe moment."),
        (("staat mijn afspraak", "bevestiging"),
         "Afspraak opzoeken{ref} en de datum en het tijdvak bevestigen.",
         "We zoeken de afspraak op in de planning. {U} ontvangt vandaag een bevestiging met de datum en het tijdvak."),
        ((),
         "Nieuwe afspraak inplannen en bevestigen. Zo nodig eerst het adres vragen.",
         "Dat plannen we graag in. {U} ontvangt deze week een voorstel voor een datum en tijdvak. Past dat niet, dan zoeken we samen een ander moment."),
    ),
    "offerte": (
        (("offertenr", "offertenummer", "offerte gekregen", "nog geldig"),
         "Bestaande offerte opzoeken{ref}, de geldigheid controleren en de actuele levertijd navragen.",
         "We zoeken de offerte erbij. {U} hoort vandaag van ons of de prijs nog geldt en wat de actuele levertijd is."),
        ((),
         "Aanvraag doorzetten naar de adviseur en een opname ter plaatse inplannen.",
         "Bedankt voor de aanvraag. Voor een passende offerte komt onze adviseur graag eerst kijken. We bellen {u} deze week om een afspraak voor een opname te maken."),
    ),
    "factuur": (
        (("kopie",),
         "Factuur opzoeken{ref} en een kopie (pdf) naar de klant sturen.",
         "We zoeken de factuur op en sturen {u} een kopie per e-mail."),
        (("termijnen", "betalingsregeling", "in één keer"),
         "Verzoek om een betalingsregeling{ref} voorleggen aan de administratie. Alleen de administratie mag een regeling toezeggen.",
         "Bedankt voor het tijdig melden. We leggen het verzoek voor aan onze administratie. {U} ontvangt binnen drie werkdagen een voorstel."),
        (("betalingsherinnering", "herinnering", "al betaald"),
         "Betaling opzoeken{ref} en de herinnering intrekken als de betaling binnen is.",
         "We zoeken de betaling op in onze administratie. Is die binnen, dan trekken we de herinnering in. {U} krijgt hierover binnen twee werkdagen bericht."),
        ((),
         "Factuur controleren{ref}. Heeft de klant gelijk: creditnota en nieuwe factuur laten maken door de administratie.",
         "Bedankt voor het bericht. We kijken de factuur zorgvuldig na. {U} hoort binnen drie werkdagen van ons en hoeft tot die tijd niets te betalen."),
    ),
    "contract": (
        (("opzeg",),
         "Opzegtermijn controleren{ref}, het contract beëindigen en schriftelijk bevestigen.",
         "We hebben de opzegging ontvangen en verwerken die in onze administratie. {U} ontvangt binnen vijf werkdagen een schriftelijke bevestiging."),
        (("verhuiz", "overzetten", "erbij", "uitbreiden", "adreswijziging"),
         "Contract opzoeken{ref}, ontbrekende gegevens opvragen (adres, merk en type toestel) en de wijziging verwerken.",
         "Dat passen we graag aan. Om het contract te wijzigen hebben we het adres en het merk en type van het toestel nodig. Stuur die gegevens gerust mee in een antwoord op dit bericht, dan volgt daarna een bevestiging."),
        ((),
         "Overzicht van de onderhoudscontracten en tarieven sturen en aanbieden om het contract af te sluiten.",
         "Bedankt voor de interesse. We sturen {u} een overzicht van onze onderhoudscontracten, met de tarieven en wat er is inbegrepen."),
    ),
    "vraag": (
        ((),
         "Vraag inhoudelijk laten beantwoorden door een collega met vakkennis. Het concept is alleen een ontvangstbevestiging: de vaste regels kunnen de vraag zelf niet beantwoorden.",
         "Bedankt voor de vraag. Een collega zoekt dit uit. {U} ontvangt uiterlijk de volgende werkdag een inhoudelijk antwoord."),
    ),
    "overig": (
        (("compliment", "top service", "bedankt voor"),
         "Compliment doorgeven aan de monteur en de klant kort bedanken.",
         "Dank voor het compliment, wat leuk om te horen! We geven het door aan de monteur."),
        ((),
         "Geen antwoord nodig. Archiveren: dit lijkt reclame of geen klantvraag.",
         ""),
    ),
}

SAFETY_ACTION = ("VEILIGHEID: klant nu bellen, niet alleen schriftelijk antwoorden. Laten ventileren, geen vuur of "
                 "schakelaars, gaskraan dicht en 0800-9009 noemen. Vandaag een monteur sturen.")
SAFETY_REPLY = ("Een gaslucht nemen we altijd serieus. Zet ramen en deuren open, gebruik geen vuur en geen "
                "lichtschakelaars in de buurt van de ketel en draai als het kan de gaskraan dicht. Bij een sterke "
                "gaslucht: ga naar buiten en bel 0800-9009 (Nationaal Storingsnummer Gas en Stroom, gratis). "
                "Wij bellen {u} nu direct om vandaag een monteur te sturen.")
SAFETY_KEYWORDS = ("gaslucht", "ruik gas", "gas ruik", "koolmonoxide", "brandlucht")
LEAK_KEYWORDS = ("lekt", "lekkage", "wateroverlast")
NO_HEAT_KEYWORDS = ("geen verwarming", "geen warm water", "uitgevallen", "foutcode")
# "Twee vragen: 1) ... 2) ..." or a text with two or more question marks after a numbered list.
SEVERAL_QUESTIONS = re.compile(r"\b(?:twee|drie|paar|aantal) vragen\b|\b2\)")
TAP_ALREADY_CLOSED = re.compile(r"kraan (?:is |staat )?(?:al )?dicht")
# The customer tried to call and did not get through.
UNREACHABLE_KEYWORDS = ("voicemail", "geen gehoor", "niet bereikbaar", "krijg niemand te pakken")


def reference_label(order_number):
    """'factuur F2026-1187' or 'opdracht ZK-41872'."""
    kind = "factuur" if order_number.upper().startswith("F") else "opdracht"
    return f"{kind} {order_number}"


def greeting(name, channel):
    """Opening line. Never guesses a gender: only uses a title the customer wrote themselves."""
    informal = channel == "whatsapp"
    if not name:
        return "Hallo," if informal else "Beste klant,"
    titled = re.match(r"(Mevr|Mw|Dhr)\. (.+)", name)
    if titled:
        title = "meneer" if titled.group(1) == "Dhr" else "mevrouw"
        return f"{'Dag' if informal else 'Beste'} {title} {titled.group(2)},"
    return f"Hallo {name.split()[0]}," if informal else f"Beste {name},"


def _is_formal(name, channel):
    return channel != "whatsapp" or bool(name and re.match(r"(Mevr|Mw|Dhr)\. ", name))


def _fill(text, formal, order_number):
    ref = f" bij {reference_label(order_number)}" if order_number else ""
    return (text.replace("{u}", "u" if formal else "je")
                .replace("{U}", "U" if formal else "Je")
                .replace("{uw}", "uw" if formal else "je")
                .replace("{ref}", ref))


def _malfunction(text, level, order_number):
    """Action and reply for a malfunction: depends on the kind of problem and the urgency."""
    if order_number:
        label = reference_label(order_number)
        lookup = f" {label[0].upper()}{label[1:]} erbij pakken en garantie of contract controleren."
    else:
        lookup = " Klantgegevens opzoeken en garantie of contract controleren."
    if any(word in text for word in SAFETY_KEYWORDS):
        return SAFETY_ACTION, SAFETY_REPLY
    if any(word in text for word in LEAK_KEYWORDS):
        # Do not tell customers to do what they already did.
        if TAP_ALREADY_CLOSED.search(text):
            opening = "Wat vervelend, zo'n lekkage. Goed dat de kraan al dicht is."
        elif any(word in text for word in ("emmer", "bakje")):
            opening = "Wat vervelend, zo'n lekkage. Goed dat het water wordt opgevangen. Draai als dat kan ook de kraan dicht."
        else:
            opening = "Wat vervelend, zo'n lekkage. Draai als dat kan de kraan dicht en vang het water op."
    elif any(word in text for word in NO_HEAT_KEYWORDS):
        opening = "Wat vervelend dat {u} zonder verwarming of warm water zit."
    else:
        opening = "Vervelend dat dit niet goed werkt."
    if level == "hoog":
        action = "Vandaag een monteur inplannen en de klant bellen met een tijdvak."
        step = ("We behandelen de melding met voorrang: een collega van de planning belt {u} vandaag "
                "om zo snel mogelijk een monteur in te plannen.")
    else:
        action = "Afspraak voor een monteur inplannen binnen een week."
        step = "We laten er graag een monteur naar kijken. {U} ontvangt deze week een voorstel voor een afspraak."
    return action + lookup, opening + " " + step


def _complaint(level):
    reply = ("Dank voor het bericht, en onze excuses. Dit is niet hoe wij willen werken. We hebben de klacht "
             "vastgelegd{ref} en doorgezet naar onze leidinggevende. ")
    if level == "hoog":
        return ("Vandaag laten terugbellen door de leidinggevende: de klant is zeer ontevreden. Klacht vastleggen{ref}. "
                "Openstaande facturen aanhouden tot de klacht is besproken.",
                reply + "Die belt {u} vandaag nog om dit persoonlijk te bespreken.")
    return ("Klacht vastleggen{ref} en doorzetten naar de leidinggevende. Klant binnen twee werkdagen laten terugbellen.",
            reply + "Die belt {u} binnen twee werkdagen om dit persoonlijk te bespreken.")


def build(message, analysis):
    """Return (action, draft_reply) for a message and its rule-based analysis."""
    text = (message.get("onderwerp", "") + "\n" + message.get("tekst", "")).lower()
    category = analysis["categorie"]
    name = analysis["gegevens"]["naam"]
    order_number = analysis["gegevens"]["ordernummer"]
    channel = message.get("kanaal", "email")

    if category == "storing":
        action, body = _malfunction(text, analysis["urgentie"], order_number)
    elif category == "klacht":
        action, body = _complaint(analysis["urgentie"])
    elif category == "offerte" and not name:
        action = "Naam, adres en situatie opvragen. Geen prijs noemen zonder gegevens."
        body = ("Bedankt voor het bericht. De prijs hangt af van de situatie ter plaatse. Stuur gerust een naam, "
                "adres en een korte omschrijving, dan maken we een vrijblijvende prijsopgave.")
    else:
        action, body = next((block[1], block[2]) for block in BLOCKS[category]
                            if not block[0] or any(word in text for word in block[0]))

    if body and any(word in text for word in UNREACHABLE_KEYWORDS):
        action = "Klant kon ons telefonisch niet bereiken: nu terugbellen. " + action
        body = "Excuses dat we telefonisch niet bereikbaar waren. " + body

    formal = _is_formal(name, channel)
    action = _fill(action, formal, order_number)
    second = analysis.get("tweede_onderwerp")
    if second:
        action += f" Let op: het bericht lijkt ook te gaan over: {config.CATEGORY_LABELS[second]}."
    if SEVERAL_QUESTIONS.search(text):
        action += " Let op: het bericht bevat meerdere vragen. Controleer of het antwoord ze allemaal behandelt."
    if not body:
        return action, ""
    body = _fill(body, formal, order_number)
    if channel == "whatsapp":
        return action, f"{greeting(name, channel)} {body[0].lower()}{body[1:]}{config.SIGNATURE_WHATSAPP}"
    return action, f"{greeting(name, channel)}\n\n{body}{config.SIGNATURE_FORMAL}"
