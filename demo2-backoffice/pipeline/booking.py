"""Proposed booking line for a record.

- inkoopfactuur  -> a purchase journal line (cost account against creditors)
- orderformulier -> a sales order line (revenue account against debtors)
- afspraakverzoek -> a planning line (date, time slot, duration)

The ledger numbers are an example chart of accounts for the fictional company.
A line is a list of {"sleutel", "label", "waarde"}; every value is text the user can edit.
"""
from decimal import Decimal

from .formats import amount_plain, date_display

TIME_SLOTS = {"ochtend": "08:00-12:00", "middag": "13:00-17:00"}
# First keyword found in the kind of work decides the estimated duration.
DURATIONS = (("storing", "1,5 uur"), ("installatie", "4 uur"), ("onderhoud", "1 uur"), ("opname", "1 uur"))


def _line(pairs):
    return [{"sleutel": key, "label": label, "waarde": value or ""} for key, label, value in pairs]


def _amounts(fields):
    return [amount_plain(Decimal(fields[key])) if fields.get(key) else ""
            for key in ("bedrag_excl", "btw_bedrag", "bedrag_incl")]


def _date(value):
    return date_display(value) if value else ""


def _vat_code(fields, prefix):
    return f"{prefix}{fields['btw_percentage']}" if fields.get("btw_percentage") else ""


def propose(record, context):
    fields, doc_type = record["velden"], record["type"]
    if doc_type == "inkoopfactuur":
        supplier = context["suppliers"].get(fields.get("leverancier"))
        excl, vat, incl = _amounts(fields)
        number = fields.get("factuurnummer")
        return _line((
            ("datum", "Datum", _date(fields.get("factuurdatum"))),
            ("dagboek", "Dagboek", "Inkoop"),
            ("rekening", "Grootboekrekening", supplier["rekening"] if supplier else ""),
            ("tegenrekening", "Tegenrekening", "1600 Crediteuren"),
            ("omschrijving", "Omschrijving", f"Factuur {number or '(nummer ontbreekt)'} {fields.get('leverancier') or ''}".strip()),
            ("relatie", "Relatie", fields.get("leverancier")),
            ("referentie", "Referentie", number),
            ("bedrag_excl", "Bedrag excl. btw", excl),
            ("btw_code", "Btw-code", _vat_code(fields, "I")),
            ("btw_bedrag", "Btw-bedrag", vat),
            ("bedrag_incl", "Bedrag incl. btw", incl),
        ))
    if doc_type == "orderformulier":
        excl, vat, incl = _amounts(fields)
        work = fields.get("werk") or ""
        account = "8100 Omzet onderhoud" if "onderhoud" in work.lower() else "8000 Omzet installatie"
        return _line((
            ("datum", "Datum", _date(fields.get("orderdatum"))),
            ("dagboek", "Dagboek", "Verkooporders"),
            ("rekening", "Grootboekrekening", account),
            ("tegenrekening", "Tegenrekening", "1300 Debiteuren"),
            ("omschrijving", "Omschrijving", work),
            ("relatie", "Relatie", fields.get("klant")),
            ("referentie", "Referentie", fields.get("opdrachtnummer")),
            ("bedrag_excl", "Bedrag excl. btw", excl),
            ("btw_code", "Btw-code", _vat_code(fields, "V")),
            ("btw_bedrag", "Btw-bedrag", vat),
            ("bedrag_incl", "Bedrag incl. btw", incl),
            ("uitvoerdatum", "Uitvoerdatum", _date(fields.get("uitvoerdatum"))),
        ))
    if doc_type == "afspraakverzoek":
        work = fields.get("soort_werk") or ""
        duration = next((hours for word, hours in DURATIONS if word in work.lower()), "1 uur")
        return _line((
            ("datum", "Datum", _date(fields.get("gewenste_datum"))),
            ("dagboek", "Agenda", "Planning"),
            ("tijdvak", "Tijdvak", TIME_SLOTS.get(fields.get("dagdeel"), "nog te bepalen")),
            ("duur", "Geschatte duur", duration),
            ("omschrijving", "Omschrijving", work),
            ("relatie", "Relatie", fields.get("naam")),
            ("adres", "Adres", fields.get("adres")),
            ("referentie", "Referentie", fields.get("referentie")),
        ))
    return []
