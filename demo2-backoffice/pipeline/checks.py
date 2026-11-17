"""Checks on a record: what is missing, what conflicts, what needs attention?

These checks are plain calculations and look-ups in the master data. They work the same
whether the record was read by the rules or by an AI model (live mode).

Every finding is a dict: {"code", "soort", "tekst", "veld"}.
"soort" is "conflict" (something contradicts), "ontbreekt" (something is missing) or "let_op" (worth a look).
"""
from datetime import date
from decimal import Decimal, InvalidOperation

from . import config
from .formats import amount_display, date_display

TOLERANCE = Decimal("0.02")
VAT_RATES = (Decimal("0.21"), Decimal("0.09"))

REQUIRED = {
    "inkoopfactuur": ("factuurnummer", "factuurdatum", "iban"),
    "orderformulier": ("opdrachtnummer", "klant", "adres", "orderdatum", "akkoord"),
    "afspraakverzoek": ("naam", "adres", "contact", "soort_werk", "gewenste_datum"),
}
# Code names that differ from "<field>_ontbreekt".
MISSING_CODES = {"gewenste_datum": "datum_ontbreekt"}


def finding(code, kind, text, field=None):
    return {"code": code, "soort": kind, "tekst": text, "veld": field}


def _amount(value):
    try:
        return Decimal(value) if value not in (None, "") else None
    except InvalidOperation:
        return None


def _date(value):
    try:
        return date.fromisoformat(value) if value else None
    except ValueError:
        return None


def _labels(doc_type):
    return dict(config.FIELDS[doc_type])


def _missing(record):
    fields, labels = record["velden"], _labels(record["type"])
    for key in REQUIRED[record["type"]]:
        if not fields.get(key):
            yield finding(MISSING_CODES.get(key, f"{key}_ontbreekt"), "ontbreekt",
                          f"{labels[key]} niet gevonden in het document.", key)


def _totals(record):
    """Do the amounts add up, and does the vat fit a known rate?"""
    fields = record["velden"]
    excl, vat, incl = (_amount(fields.get(key)) for key in config.AMOUNT_FIELDS)
    if None in (excl, vat, incl):
        yield finding("bedrag_ontbreekt", "ontbreekt",
                      "Niet alle bedragen (excl. btw, btw, incl. btw) zijn gevonden.", "bedrag_incl")
        return
    if abs(excl + vat - incl) > TOLERANCE:
        yield finding("totaal_klopt_niet", "conflict",
                      f"Bedrag excl. btw plus btw is {amount_display(excl + vat)}, maar het totaal op het "
                      f"document is {amount_display(incl)}.", "bedrag_incl")
    if not any(abs(excl * rate - vat) <= TOLERANCE for rate in VAT_RATES):
        yield finding("btw_klopt_niet", "conflict",
                      f"Btw-bedrag {amount_display(vat)} past niet bij 21% of 9% van {amount_display(excl)}.",
                      "btw_bedrag")
    elif abs(excl * VAT_RATES[1] - vat) <= TOLERANCE and excl > 0:
        yield finding("laag_btw_tarief", "let_op",
                      "Er is 9% btw berekend. Controleer of het lage tarief hier terecht is.", "btw_bedrag")
    items = record.get("regels") or []
    if items:
        total = sum(_amount(item["bedrag"]) or Decimal(0) for item in items)
        if abs(total - excl) > TOLERANCE:
            yield finding("regels_tellen_niet_op", "conflict",
                          f"De regels tellen op tot {amount_display(total)}, maar het subtotaal is "
                          f"{amount_display(excl)}.", "bedrag_excl")


def _invoice(record, context, doc_id):
    fields = record["velden"]
    supplier = context["suppliers"].get(fields.get("leverancier"))
    if supplier is None:
        yield finding("leverancier_onbekend", "let_op",
                      f"Leverancier '{fields.get('leverancier')}' staat niet in de stamgegevens. Controleer de "
                      "gegevens en kies zelf een grootboekrekening.", "leverancier")
    elif fields.get("iban") and fields["iban"] != supplier["iban"]:
        yield finding("iban_wijkt_af", "conflict",
                      f"IBAN op de factuur ({fields['iban']}) wijkt af van het bekende IBAN van deze leverancier "
                      f"({supplier['iban']}). Niet betalen voordat dit telefonisch is nagevraagd.", "iban")
    order_number, excl = fields.get("inkooporder"), _amount(fields.get("bedrag_excl"))
    if order_number:
        order = context["purchase_orders"].get(order_number)
        if order is None:
            yield finding("inkooporder_onbekend", "conflict",
                          f"Inkooporder {order_number} komt niet voor in de lijst met inkooporders.", "inkooporder")
        elif excl is not None and abs(order["bedrag_excl"] - excl) > TOLERANCE:
            yield finding("bedrag_wijkt_af_van_inkooporder", "conflict",
                          f"Bedrag excl. btw ({amount_display(excl)}) wijkt af van inkooporder {order_number} "
                          f"({amount_display(order['bedrag_excl'])}). Verschil: "
                          f"{amount_display(abs(order['bedrag_excl'] - excl))}.", "bedrag_excl")
    elif supplier and supplier["inkooporder_verplicht"]:
        yield finding("inkooporder_ontbreekt", "ontbreekt",
                      "Geen inkoopordernummer gevonden; voor deze leverancier wordt dat verwacht.", "inkooporder")
    if fields.get("factuurnummer"):
        key = (fields.get("leverancier"), fields["factuurnummer"])
        earlier = context["seen_invoices"].get(key)
        if earlier:
            yield finding("dubbele_factuur", "conflict",
                          f"Factuurnummer {fields['factuurnummer']} van deze leverancier komt ook voor in document "
                          f"{earlier}. Mogelijk een dubbele factuur.", "factuurnummer")
        else:
            context["seen_invoices"][key] = doc_id


def _order(record):
    fields = record["velden"]
    ordered, planned = _date(fields.get("orderdatum")), _date(fields.get("uitvoerdatum"))
    if ordered and planned and planned < ordered:
        yield finding("uitvoerdatum_voor_orderdatum", "conflict",
                      f"Uitvoerdatum {date_display(fields['uitvoerdatum'])} ligt vóór de orderdatum "
                      f"{date_display(fields['orderdatum'])}.", "uitvoerdatum")


def _appointment(record):
    fields = record["velden"]
    wanted = _date(fields.get("gewenste_datum"))
    received = _date(fields.get("ontvangen")) or config.REFERENCE_DATE
    if wanted is None:
        return
    if wanted < received:
        yield finding("datum_in_verleden", "conflict",
                      f"Gewenste datum {date_display(fields['gewenste_datum'])} ligt vóór de datum van ontvangst "
                      f"{date_display(received.isoformat())}.", "gewenste_datum")
    elif wanted.weekday() == 6:
        yield finding("datum_op_zondag", "conflict",
                      f"Gewenste datum {date_display(fields['gewenste_datum'])} valt op een zondag.", "gewenste_datum")


def new_context(suppliers, purchase_orders):
    """Master data plus a memory of invoice numbers seen so far (for duplicate detection)."""
    return {"suppliers": suppliers, "purchase_orders": purchase_orders, "seen_invoices": {}}


def check(record, context, doc_id):
    """Return all findings for one record. Order: conflicts first, then missing data, then attention points."""
    doc_type = record["type"]
    if doc_type == "onbekend":
        return [finding("type_onbekend", "let_op", "Het soort document is niet herkend. Handmatig verwerken.")]
    findings = list(_missing(record))
    if doc_type in ("inkoopfactuur", "orderformulier"):
        findings += list(_totals(record))
    if doc_type == "inkoopfactuur":
        findings += list(_invoice(record, context, doc_id))
    elif doc_type == "orderformulier":
        findings += list(_order(record))
    else:
        findings += list(_appointment(record))
    order = {"conflict": 0, "ontbreekt": 1, "let_op": 2}
    return sorted(findings, key=lambda item: order[item["soort"]])
