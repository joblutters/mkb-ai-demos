"""Rule-based analysis of one customer message. No AI model is involved here.

A message is a dict with the keys from berichten.csv:
id, kanaal, ontvangen, afzender, contact, onderwerp, tekst.

Everything is done with keyword lists and regular expressions, so every
decision can be explained: the matched keywords are returned as the reason.
"""
import re

# keyword -> weight, per category. Matching is done on lower-cased subject + text.
# A keyword counts once, no matter how often it appears.
CATEGORY_KEYWORDS = {
    "klacht": {
        "klacht": 3, "belachelijk": 3, "schandalig": 3, "niet netjes": 3, "niet kunnen": 3,
        "klaar mee": 3, "tweede keer": 3, "derde keer": 3, "nog steeds niks": 3,
        "nog steeds niets": 3, "ontevreden": 3, "teleurgesteld": 3, "onacceptabel": 3,
        "te laat": 2, "vies achtergelaten": 2,
    },
    "storing": {
        "storing": 2, "foutcode": 2, "geen verwarming": 2, "geen warm water": 2, "lekt": 2,
        "lekkage": 2, "uitgevallen": 2, "doet het niet": 2, "kapot": 2, "druppelt": 2,
        "gaslucht": 4, "wateroverlast": 3, "tikkend": 2, "niet warm": 2, "lauw": 1,
        "defect": 2, "werkt niet": 2,
    },
    "factuur": {
        "factuur": 3, "betalingsherinnering": 3, "betaald": 1, "betalen": 1, "termijnen": 2,
        "betalingsregeling": 3, "creditnota": 2, "voorrijkosten": 2,
    },
    "afspraak": {
        "afspraak": 3, "verzetten": 2, "hoe laat komt": 3, "monteur zou": 2, "later komen": 3,
        "kan het ook op": 2, "wanneer hebben jullie tijd": 3, "onderhoudsbeurt": 2, "inplannen": 1,
    },
    "offerte": {
        "offerte": 3, "prijsopgave": 3, "wat kost": 1, "nieuwe ketel": 2, "levertijd": 1, "opname": 1,
    },
    "contract": {
        "onderhoudscontract": 3, "contract": 1, "opzeggen": 3, "contractnummer": 1,
        "overzetten": 2, "abonnement": 2,
    },
    "vraag": {
        "subsidie": 3, "handleiding": 3, "werken jullie": 3, "zijn jullie": 2,
        "gecertificeerd": 3, "erkend": 2, "openingstijden": 3,
    },
    "overig": {
        "complimenten": 5, "top service": 5, "toppositie": 4, "gratis scan": 4, "beste ondernemer": 4,
    },
}
# When two categories have the same score, the one that comes first here wins.
TIE_BREAK_ORDER = ("klacht", "storing", "factuur", "afspraak", "offerte", "contract", "vraag", "overig")
# A second category is reported as "also about" when it scores at least this much.
SECOND_TOPIC_MIN_SCORE = 3
# The result is flagged as uncertain when the best category leads by this many points or fewer.
UNCERTAIN_MARGIN = 1

SAFETY_KEYWORDS = ("gaslucht", "ruik gas", "gas ruik", "koolmonoxide", "brandlucht")
HIGH_ANY = ("spoed", "zo snel mogelijk", "z.s.m", "vandaag nog", "wateroverlast")
HIGH_BY_CATEGORY = {
    "storing": ("geen verwarming", "geen warm water", "lekt", "lekkage", "uitgevallen", "foutcode"),
    "klacht": ("tweede keer", "derde keer", "klaar mee", "opzeg", "zeg ik", "advocaat"),
    "afspraak": ("vandaag",),
}
LOW_HINTS = ("geen haast", "geen spoed")
DEFAULT_URGENCY = {
    "storing": "normaal", "afspraak": "normaal", "offerte": "normaal", "factuur": "normaal",
    "klacht": "normaal", "contract": "laag", "vraag": "laag", "overig": "laag",
}
# Boiler pressure below 1 bar, e.g. "de druk staat op 0,4".
LOW_PRESSURE = re.compile(r"druk\D{0,25}0[,.]\d")

ORDER_NUMBER = re.compile(r"\b(ZK-\d{4,6}|F\d{4}-\d{3,5})\b", re.IGNORECASE)

_MONTHS = "januari|februari|maart|april|mei|juni|juli|augustus|september|oktober|november|december"
_WEEKDAYS = "maandag|dinsdag|woensdag|donderdag|vrijdag|zaterdag|zondag"
# Tried in this order; the first pattern that matches wins.
DATE_PATTERNS = (
    re.compile(rf"\b\d{{1,2}} (?:{_MONTHS})(?: \d{{4}})?\b", re.IGNORECASE),
    re.compile(r"\b\d{1,2}[-/]\d{1,2}(?:[-/]\d{2,4})?\b"),
    re.compile(rf"\b(?:(?:vorige week|afgelopen|aanstaande|komende) )?(?:{_WEEKDAYS})\b", re.IGNORECASE),
    re.compile(r"\b(?:vandaag|morgen|overmorgen|gisteren|gisteravond|vannacht|vanavond|vanmiddag|"
               r"vanochtend|vanmorgen|vorige week|vorige maand)\b", re.IGNORECASE),
    re.compile(rf"\bin (?:{_MONTHS})\b", re.IGNORECASE),
)

_NAME_WORD = r"[A-ZÀ-Ý][A-Za-zÀ-ÿ'’-]+"
_PARTICLES = r"(?:van|de|den|der|ter|ten|te|el|al)"
_TITLE = r"(?:(?:Mevr|Dhr|Mw)\. )?"
_NAME = rf"{_TITLE}{_NAME_WORD}(?: (?:{_PARTICLES} ){{0,2}}{_NAME_WORD}){{0,3}}"
_CLOSINGS = r"(?:[Gg]roetjes|[Gg]roeten|[Gg]roet|[Gg]r|[Mm]vg|MVG|[Hh]oogachtend)"
NAME_INTRO = re.compile(rf"\b({_NAME}) hier\b")                      # "Henk Verbeek hier"
NAME_AFTER_CLOSING = re.compile(rf"\b{_CLOSINGS}[,.!]?\s+({_NAME})\s*$")  # "Mvg Bram de Groot"
NAME_AT_END = re.compile(rf"(?:^|[.!?\n])\s*({_NAME})\s*$")          # "... thuis. Sophie Meijer"
TRAILING_REFERENCE = re.compile(
    r"[,.]?\s*(?:opdracht(?:nummer)?\s*)?(?:ZK-\d+|F\d{4}-\d+)\s*$", re.IGNORECASE)
# First words that are never a person's name.
NOT_A_NAME = {
    "onbekend", "team", "klantenservice", "administratie", "info", "noreply", "hallo", "hoi",
    "dag", "bedankt", "dank", "groet", "groeten", "complimenten", "spoed", "graag", "alvast",
    "goedemorgen", "goedemiddag", "goedenavond", "telefonisch",
}


def _haystack(message):
    """Lower-cased subject and text, the input for all keyword matching."""
    return (message.get("onderwerp", "") + "\n" + message.get("tekst", "")).lower()


def score_categories(message):
    """Return {category: (score, [matched keywords])} for every category."""
    text = _haystack(message)
    scores = {}
    for category, keywords in CATEGORY_KEYWORDS.items():
        hits = [word for word in keywords if word in text]
        scores[category] = (sum(keywords[word] for word in hits), hits)
    return scores


def classify(message):
    """Pick the best category.

    Returns (category, matched_keywords, second_category_or_None, uncertain).
    Without any keyword match: 'vraag' if the text contains a question mark, else 'overig'.
    `uncertain` is True when nothing matched or when the runner-up is almost as strong.
    """
    scores = score_categories(message)
    ranked = sorted(TIE_BREAK_ORDER, key=lambda cat: (-scores[cat][0], TIE_BREAK_ORDER.index(cat)))
    best, runner_up = ranked[0], ranked[1]
    if scores[best][0] == 0:
        fallback = "vraag" if "?" in message.get("tekst", "") else "overig"
        return fallback, [], None, True
    uncertain = scores[best][0] - scores[runner_up][0] <= UNCERTAIN_MARGIN
    second = runner_up if scores[runner_up][0] >= SECOND_TOPIC_MIN_SCORE else None
    return best, scores[best][1], second, uncertain


def urgency(message, category):
    """Return (urgency, [keywords that decided it])."""
    text = _haystack(message)
    if category == "overig":
        return "laag", []
    hits = [word for word in SAFETY_KEYWORDS if word in text]
    if hits:
        return "hoog", hits
    # The customer says there is no rush: never 'hoog', a malfunction stays 'normaal'.
    hits = [word for word in LOW_HINTS if word in text]
    if hits:
        return ("normaal" if category == "storing" else "laag"), hits
    hits = [word for word in HIGH_ANY if word in text]
    hits += [word for word in HIGH_BY_CATEGORY.get(category, ()) if word in text]
    if category == "storing" and LOW_PRESSURE.search(text):
        hits.append("lage ketel druk")
    if hits:
        return "hoog", hits
    if category == "contract" and "opzeg" in text:
        return "normaal", ["opzeg"]
    if category == "factuur" and "kopie" in text:
        return "laag", ["kopie"]
    return DEFAULT_URGENCY[category], []


def extract_order_number(message):
    """First order number (ZK-12345) or invoice number (F2026-1234), or None."""
    match = ORDER_NUMBER.search(message.get("onderwerp", "") + "\n" + message.get("tekst", ""))
    return match.group(1).upper() if match else None


def extract_date(message):
    """The date the customer mentions, as written in the message, or None."""
    text = message.get("tekst", "")
    for pattern in DATE_PATTERNS:
        match = pattern.search(text)
        if match:
            found = match.group(0).lower()
            return found[3:] if found.startswith("in ") else found
    return None


def _is_person_name(candidate):
    return bool(candidate) and candidate.split()[0].lower().rstrip(".") not in NOT_A_NAME


def _name_from_text(text):
    """Look for a name in the message itself: an introduction or a signature."""
    match = NAME_INTRO.search(text)
    if match and _is_person_name(match.group(1)):
        return match.group(1)
    stripped = TRAILING_REFERENCE.sub("", text.strip())
    for pattern in (NAME_AFTER_CLOSING, NAME_AT_END):
        match = pattern.search(stripped)
        if match and _is_person_name(match.group(1)):
            return match.group(1)
    return None


def extract_name(message):
    """Customer name: full sender name if available, else a name found in the text, else None."""
    sender = (message.get("afzender") or "").strip()
    if _is_person_name(sender) and len(sender.split()) >= 2:
        return sender
    from_text = _name_from_text(message.get("tekst", ""))
    if from_text:
        return from_text
    return sender if _is_person_name(sender) else None


def analyse(message):
    """Run all rules on one message and return the analysis (without action and reply)."""
    category, category_hits, second, uncertain = classify(message)
    level, urgency_hits = urgency(message, category)
    if category_hits:
        reason = "Categorie op basis van: " + ", ".join(f"'{word}'" for word in category_hits) + "."
    else:
        reason = "Geen bekende trefwoorden gevonden; ingedeeld op basis van wel of geen vraagteken."
    if urgency_hits:
        reason += f" Urgentie {level} door: " + ", ".join(f"'{word}'" for word in urgency_hits) + "."
    else:
        reason += f" Urgentie {level}: standaard voor deze categorie."
    if uncertain and category_hits:
        reason += " Onzeker: een andere categorie scoort bijna even hoog."
    return {
        "categorie": category,
        "urgentie": level,
        "onzeker": uncertain,
        "gegevens": {
            "naam": extract_name(message),
            "ordernummer": extract_order_number(message),
            "datum": extract_date(message),
        },
        "reden": reason,
        "tweede_onderwerp": second,
    }
