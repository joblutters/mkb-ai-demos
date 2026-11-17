"""Shared settings for the pipeline: company details, categories and file locations."""
from pathlib import Path

# Project root = the folder that contains index.html (one level above this package).
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INPUT = PROJECT_ROOT / "data" / "berichten.csv"
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "resultaten.js"
DEFAULT_LABELS = PROJECT_ROOT / "data" / "handlabels.csv"
# Control set: messages written AFTER the rules were finished. The rules were never tuned on them.
CONTROL_INPUT = PROJECT_ROOT / "data" / "controle_berichten.csv"
CONTROL_LABELS = PROJECT_ROOT / "data" / "controle_labels.csv"

# The company is fictional. These texts end up in the Dutch draft replies.
COMPANY_NAME = "Zuiderkroon Installatietechniek"
COMPANY_PLACE = "Markhoven (fictief dorp bij Breda)"
SIGNATURE_FORMAL = "\n\nMet vriendelijke groet,\nKlantenservice Zuiderkroon Installatietechniek"
SIGNATURE_WHATSAPP = "\n\nGroet, klantenservice Zuiderkroon"

CATEGORIES = ("storing", "afspraak", "offerte", "factuur", "klacht", "contract", "vraag", "overig")
URGENCIES = ("hoog", "normaal", "laag")
CHANNELS = ("email", "whatsapp", "formulier")

# Dutch display names, used when one message seems to be about two topics.
CATEGORY_LABELS = {
    "storing": "Storing",
    "afspraak": "Afspraak",
    "offerte": "Offerte",
    "factuur": "Factuur en betaling",
    "klacht": "Klacht",
    "contract": "Onderhoudscontract",
    "vraag": "Algemene vraag",
    "overig": "Overig",
}
