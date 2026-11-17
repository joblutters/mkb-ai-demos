"""Shared settings for the back office pipeline: file locations, document types and field lists."""
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCUMENTS_DIR = ROOT / "documenten"
SUPPLIERS_FILE = ROOT / "stamdata" / "leveranciers.csv"
PURCHASE_ORDERS_FILE = ROOT / "stamdata" / "inkooporders.csv"
RESULTS_FILE = ROOT / "data" / "resultaten.json"
LABELS_FILE = ROOT / "data" / "handlabels.csv"
PAGE_FILE = ROOT / "index.html"
# Control set: documents written AFTER the rules were finished. The rules were never tuned on them.
CONTROL_DIR = ROOT / "controle" / "documenten"
CONTROL_LABELS = ROOT / "controle" / "handlabels.csv"

COMPANY_NAME = "Zuiderkroon Installatietechniek"
# Fixed "today" of the demo. Results never depend on the real date, so every run gives the same output.
REFERENCE_DATE = date(2026, 11, 17)

TYPES = ("inkoopfactuur", "orderformulier", "afspraakverzoek", "onbekend")
TYPE_LABELS = {
    "inkoopfactuur": "Inkoopfactuur",
    "orderformulier": "Orderformulier",
    "afspraakverzoek": "Afspraakverzoek",
    "onbekend": "Onbekend document",
}

# Extracted fields per document type: (key, Dutch label). The order is the display order.
FIELDS = {
    "inkoopfactuur": (
        ("leverancier", "Leverancier"), ("factuurnummer", "Factuurnummer"), ("factuurdatum", "Factuurdatum"),
        ("inkooporder", "Inkooporder"), ("bedrag_excl", "Bedrag excl. btw"), ("btw_bedrag", "Btw-bedrag"),
        ("bedrag_incl", "Bedrag incl. btw"), ("iban", "IBAN"),
    ),
    "orderformulier": (
        ("opdrachtnummer", "Opdrachtnummer"), ("klant", "Klant"), ("adres", "Adres"), ("orderdatum", "Orderdatum"),
        ("werk", "Werkzaamheden"), ("uitvoerdatum", "Uitvoerdatum"), ("bedrag_excl", "Bedrag excl. btw"),
        ("btw_bedrag", "Btw-bedrag"), ("bedrag_incl", "Bedrag incl. btw"), ("akkoord", "Akkoord klant"),
    ),
    "afspraakverzoek": (
        ("naam", "Naam"), ("adres", "Adres"), ("contact", "Telefoon of e-mail"), ("soort_werk", "Soort werk"),
        ("gewenste_datum", "Gewenste datum"), ("dagdeel", "Dagdeel"), ("referentie", "Contract-/opdrachtnummer"),
        ("ontvangen", "Ontvangen op"),
    ),
    "onbekend": (),
}
AMOUNT_FIELDS = ("bedrag_excl", "btw_bedrag", "bedrag_incl")
DATE_FIELDS = ("factuurdatum", "orderdatum", "uitvoerdatum", "gewenste_datum", "ontvangen")
