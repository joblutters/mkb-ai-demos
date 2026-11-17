"""Rule-based reading of a document: which type is it and which fields does it contain?

No AI model is involved. Everything is done with keyword lists and regular expressions.
The result is a "record": {"type": ..., "velden": {key: text or None}, "regels": [line items]}.
Dates are stored as 'YYYY-MM-DD', amounts as '1250.00', so the checks can calculate with them.
"""
import re
from datetime import date
from decimal import Decimal

from . import config

MONTHS = {name: number for number, name in enumerate(
    ("januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus", "september",
     "oktober", "november", "december"), start=1)}
AMOUNT = r"(\d{1,3}(?:\.\d{3})+,\d{2}|\d+,\d{2})"

# keyword -> weight per document type; the type with the highest total wins.
TYPE_KEYWORDS = {
    "inkoopfactuur": {"factuur": 3, "factuurnummer": 2, "factuurnr": 2, "iban": 2, "te voldoen": 1, "te betalen": 1},
    "orderformulier": {"orderformulier": 5, "opdrachtbon": 5, "akkoord klant": 3, "handtekening klant": 3,
                       "uitvoerdatum": 2, "werkzaamheden": 1},
    "afspraakverzoek": {"afspraakverzoek": 5, "afspraak": 3, "gewenste datum": 3, "dagdeel": 2, "soort werk": 2},
}

# "2 x Radiator type 22 à € 310,00   € 620,00"
ITEM_LINE = re.compile(rf"^[ \t]*(\d+)[ \t]*x[ \t]+(.+?)[ \t]+à[ \t]*€?[ \t]*{AMOUNT}[ \t]+€?[ \t]*{AMOUNT}[ \t]*$",
                       re.IGNORECASE)
# "Subtotaal: € 1.250,00" or "Netto bedrag     842,50"
TOTAL_LINE = re.compile(rf"^[ \t]*(.*?)[ \t:]*€?[ \t]*{AMOUNT}[ \t]*$")
INVOICE_NUMBER = (
    re.compile(r"^[ \t]*(?:factuurnummer|factuurnr\.?|factuur nr\.?)[ \t]*[:#]?[ \t]*(\S+)[ \t]*$",
               re.IGNORECASE | re.MULTILINE),
    re.compile(r"^[ \t]*factuur[ \t]+([A-Z0-9][\w/-]*\d[\w/-]*)[ \t]*$", re.IGNORECASE | re.MULTILINE),
)
PURCHASE_ORDER = re.compile(r"\bPO-\d{3,6}\b")
IBAN = re.compile(r"\b([A-Z]{2}\d{2} ?[A-Z]{4}(?: ?\d{4}){2} ?\d{2})\b")
ORDER_NUMBER = re.compile(r"\bZK-\d{4,6}\b")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
NUMERIC_DATE = re.compile(r"\b(\d{1,2})[-/](\d{1,2})[-/](\d{4})\b")
WRITTEN_DATE = re.compile(rf"\b(\d{{1,2}}) ({'|'.join(MONTHS)})(?: (\d{{4}}))?\b", re.IGNORECASE)


def detect_type(text):
    """Return the document type with the highest keyword score, or 'onbekend'."""
    low = text.lower()
    best, best_score = "onbekend", 0
    for doc_type, keywords in TYPE_KEYWORDS.items():
        score = sum(weight for word, weight in keywords.items() if word in low)
        if score > best_score:
            best, best_score = doc_type, score
    return best


def parse_amount(text):
    """'€ 1.250,00' -> Decimal('1250.00'); None if there is no amount."""
    match = re.search(AMOUNT, text or "")
    return Decimal(match.group(1).replace(".", "").replace(",", ".")) if match else None


def parse_date(text, default_year=config.REFERENCE_DATE.year):
    """'12-11-2026', '12/11/2026' or '27 november' -> date; None if there is no valid date."""
    text = text or ""
    try:
        match = NUMERIC_DATE.search(text)
        if match:
            return date(int(match.group(3)), int(match.group(2)), int(match.group(1)))
        match = WRITTEN_DATE.search(text)
        if match:
            return date(int(match.group(3) or default_year), MONTHS[match.group(2).lower()], int(match.group(1)))
    except ValueError:
        return None
    return None


def label_value(text, labels):
    """Value after 'Label:' at the start of a line, for the first label that has one. Empty -> None."""
    for label in labels:
        pattern = re.compile(rf"^[ \t]*{re.escape(label)}[ \t]*:[ \t]*(.*)$", re.IGNORECASE | re.MULTILINE)
        for match in pattern.finditer(text):
            value = match.group(1).strip()
            if value:
                return value
    return None


def _iso(value):
    return value.isoformat() if value else None


def _text(value):
    return str(value) if value is not None else None


def read_amounts(text):
    """Find the totals (excl, vat, incl), the vat percentage and the line items."""
    totals = {"bedrag_excl": None, "btw_bedrag": None, "bedrag_incl": None}
    percentage, items = None, []
    for line in text.splitlines():
        item = ITEM_LINE.match(line)
        if item:
            items.append({"aantal": int(item.group(1)), "omschrijving": item.group(2).strip(),
                          "bedrag": str(parse_amount(item.group(4)))})
            continue
        total = TOTAL_LINE.match(line)
        if not total:
            continue
        key = total.group(1).lower()
        if "btw" in key and "excl" not in key and "incl" not in key:
            kind = "btw_bedrag"
            found = re.search(r"(\d{1,2})[ \t]*%", key)
            percentage = int(found.group(1)) if found and percentage is None else percentage
        elif any(word in key for word in ("excl", "subtotaal", "netto")):
            kind = "bedrag_excl"
        elif any(word in key for word in ("incl", "te voldoen", "te betalen", "totaal")):
            kind = "bedrag_incl"
        else:
            continue
        if totals[kind] is None:
            totals[kind] = str(parse_amount(total.group(2)))
    return totals, percentage, items


def _supplier(text, suppliers):
    """A known supplier whose name is in the text, else the first line of the document."""
    low = text.lower()
    for name in suppliers:
        if name.lower() in low:
            return name
    for line in text.splitlines():
        if line.strip():
            return line.replace("(fictief)", "").strip()
    return None


def extract_invoice(text, suppliers):
    totals, percentage, items = read_amounts(text)
    number = next((m.group(1) for m in (p.search(text) for p in INVOICE_NUMBER) if m), None)
    order = PURCHASE_ORDER.search(text)
    iban = IBAN.search(text)
    fields = {
        "leverancier": _supplier(text, suppliers),
        "factuurnummer": number,
        "factuurdatum": _iso(parse_date(label_value(text, ("factuurdatum", "datum factuur", "datum")))),
        "inkooporder": order.group(0) if order else None,
        "iban": iban.group(1).replace(" ", "") if iban else None,
        "btw_percentage": _text(percentage),
    }
    fields.update(totals)
    return fields, items


def extract_order(text):
    totals, percentage, items = read_amounts(text)
    number = ORDER_NUMBER.search(label_value(text, ("opdrachtnummer", "ordernummer")) or "")
    approval = (label_value(text, ("akkoord klant", "handtekening klant")) or "").lower()
    fields = {
        "opdrachtnummer": number.group(0) if number else None,
        "klant": label_value(text, ("klant", "naam klant")),
        "adres": label_value(text, ("adres",)),
        "orderdatum": _iso(parse_date(label_value(text, ("orderdatum", "datum")))),
        "werk": label_value(text, ("werkzaamheden", "omschrijving")),
        "uitvoerdatum": _iso(parse_date(label_value(text, ("gewenste uitvoerdatum", "uitvoerdatum")))),
        "akkoord": "ja" if approval.startswith(("ja", "getekend", "akkoord")) else None,
        "btw_percentage": _text(percentage),
    }
    fields.update(totals)
    return fields, items


def extract_appointment(text):
    name = label_value(text, ("naam",))
    if not name:
        sender = label_value(text, ("van",))
        name = sender.split("<")[0].strip() if sender else None
    address = label_value(text, ("adres",))
    if not address:
        match = re.search(r"adres is ([^.\n]+)", text, re.IGNORECASE)
        address = match.group(1).strip() if match else None
    phone = label_value(text, ("telefoon", "tel.", "tel"))
    email = EMAIL.search(text)
    contact = " / ".join(part for part in (phone, email.group(0) if email else None) if part) or None
    body = "\n".join(line for line in text.splitlines() if not line.lower().lstrip().startswith("ontvangen"))
    wanted = label_value(text, ("gewenste datum", "voorkeursdatum"))
    wanted_date = parse_date(wanted) if wanted else parse_date(body)
    part = label_value(text, ("dagdeel",))
    part = part.lower() if part else body.lower()
    reference = ORDER_NUMBER.search(text)
    fields = {
        "naam": name,
        "adres": address,
        "contact": contact,
        "soort_werk": label_value(text, ("soort werk", "betreft", "onderwerp")),
        "gewenste_datum": _iso(wanted_date),
        "dagdeel": "ochtend" if "ochtend" in part else ("middag" if "middag" in part else None),
        "referentie": reference.group(0) if reference else None,
        "ontvangen": _iso(parse_date(label_value(text, ("ontvangen",)))),
    }
    return fields, []


def extract(text, suppliers=()):
    """Read one document. `suppliers` is a collection of known supplier names."""
    doc_type = detect_type(text)
    if doc_type == "inkoopfactuur":
        fields, items = extract_invoice(text, suppliers)
    elif doc_type == "orderformulier":
        fields, items = extract_order(text)
    elif doc_type == "afspraakverzoek":
        fields, items = extract_appointment(text)
    else:
        fields, items = {}, []
    return {"type": doc_type, "velden": fields, "regels": items}
