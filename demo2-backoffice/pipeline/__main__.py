"""Command line entry point (run from the folder demo2-backoffice).

    py -m pipeline              rule-based run: documenten/*.txt -> data/resultaten.json + index.html
    py -m pipeline --evaluate   compare the rules with the hand-made labels, write nothing
    py -m pipeline --live       let the Claude API read the documents (only if ANTHROPIC_API_KEY is set)
"""
import argparse
import os
import sys
from decimal import Decimal, InvalidOperation

from . import booking, checks, config, evaluate, live, parsing, storage
from .formats import amount_display, date_display


def _display(key, value):
    """Field value as shown on the page."""
    if not value:
        return None
    try:
        if key in config.AMOUNT_FIELDS:
            return amount_display(Decimal(value))
        if key in config.DATE_FIELDS:
            return date_display(value)
    except (InvalidOperation, ValueError):
        pass
    return value


def _title(record):
    fields = record["velden"]
    parts = {
        "inkoopfactuur": (fields.get("leverancier") or "Onbekende leverancier", fields.get("factuurnummer") or "geen nummer"),
        "orderformulier": (fields.get("klant") or "Onbekende klant", fields.get("opdrachtnummer") or "geen nummer"),
        "afspraakverzoek": (fields.get("naam") or "Onbekende afzender", fields.get("soort_werk") or "afspraak"),
    }.get(record["type"], ("Niet herkend document",))
    return " · ".join(parts)


def build_result(document, record, context, source):
    """Checks, booking line and display values for one document."""
    findings = checks.check(record, context, document["id"])
    return {
        "id": document["id"],
        "bestand": document["bestand"],
        "tekst": document["tekst"],
        "type": record["type"],
        "type_label": config.TYPE_LABELS[record["type"]],
        "titel": _title(record),
        "velden": [{"sleutel": key, "label": label, "waarde": _display(key, record["velden"].get(key))}
                   for key, label in config.FIELDS[record["type"]]],
        "meldingen": findings,
        "boeking": booking.propose(record, context),
        "bron": source,
    }


def process(documents, context, use_live=False, api_key=None, model=live.DEFAULT_MODEL, transport=None, log=print):
    """Analyse all documents. Returns (results, number of documents read by the AI model).

    In live mode a document that fails falls back to the rules, so there is always a result.
    """
    results, live_count = [], 0
    names = list(context["suppliers"])
    for document in documents:
        record, source = None, "regels"
        if use_live:
            try:
                kwargs = {"transport": transport} if transport else {}
                record, source = live.extract_live(document["tekst"], api_key, model, **kwargs), "claude"
                live_count += 1
            except live.LiveError as error:
                log(f"  {document['id']}: live-modus mislukt ({error}); vaste regels gebruikt")
        if record is None:
            record = parsing.extract(document["tekst"], names)
        results.append(build_result(document, record, context, source))
    return results, live_count


def load_context():
    return checks.new_context(storage.read_suppliers(config.SUPPLIERS_FILE),
                              storage.read_purchase_orders(config.PURCHASE_ORDERS_FILE))


def control_report():
    """Evaluation of the rules on the control set, or None if there is no control set."""
    if not (config.CONTROL_DIR.exists() and config.CONTROL_LABELS.exists()):
        return None
    results, _ = process(storage.read_documents(config.CONTROL_DIR), load_context())
    return evaluate.evaluate(results, storage.read_labels(config.CONTROL_LABELS))


def build_meta(results, live_count, model, documents_dir, labels_path):
    total = len(results)
    if live_count == 0:
        source, label = "regels", "Regelgebaseerde pipeline (vaste regels, geen AI-model)"
    elif live_count == total:
        source, label = "claude", f"Documenten gelezen door de Claude API (model {model}); controles door eigen code"
    else:
        source, label = "gemengd", f"Claude API voor {live_count} van {total} documenten, vaste regels voor de rest"
    quality = {}
    same_input = os.path.abspath(documents_dir) == os.path.abspath(config.DOCUMENTS_DIR)
    if same_input and os.path.exists(labels_path):
        quality["demoset"] = evaluate.summary(evaluate.evaluate(results, storage.read_labels(labels_path)))
    control = control_report()
    if control:
        quality["controleset"] = evaluate.summary(control)
    return {"bedrijf": config.COMPANY_NAME, "modus": "demo", "bron": source, "bron_label": label,
            "peildatum": config.REFERENCE_DATE.isoformat(), "kwaliteit": quality}


def main(argv=None, transport=None, log=print):
    parser = argparse.ArgumentParser(prog="py -m pipeline", description="Backoffice-assistent: documenten verwerken.")
    parser.add_argument("--documents", default=str(config.DOCUMENTS_DIR), help="map met documenten (.txt)")
    parser.add_argument("--output", default=str(config.RESULTS_FILE), help="resultatenbestand (JSON)")
    parser.add_argument("--page", default=str(config.PAGE_FILE), help="index.html waarin de data wordt gezet")
    parser.add_argument("--labels", default=str(config.LABELS_FILE), help="CSV met handlabels")
    parser.add_argument("--live", action="store_true", help="laat de Claude API de documenten lezen")
    parser.add_argument("--evaluate", action="store_true", help="vergelijk de vaste regels met de handlabels")
    parser.add_argument("--model", default=os.environ.get("BACKOFFICE_MODEL", live.DEFAULT_MODEL))
    args = parser.parse_args(argv)

    try:
        documents = storage.read_documents(args.documents)
        context = load_context()
    except (OSError, ValueError, KeyError) as error:
        log(f"Fout bij het lezen van de invoer: {error}")
        return 1

    if args.evaluate:
        results, _ = process(documents, context, log=log)
        log(evaluate.format_report(evaluate.evaluate(results, storage.read_labels(args.labels)),
                                   "DEMOSET: de documenten waarop de vaste regels zijn afgesteld"))
        control = control_report()
        if control:
            log("")
            log(evaluate.format_report(control, "CONTROLESET: nieuwe documenten die de regels nooit hebben gezien"))
        return 0

    api_key = live.get_api_key()
    use_live = args.live and api_key is not None
    if args.live and api_key is None:
        log("ANTHROPIC_API_KEY is niet ingesteld: live-modus overgeslagen, vaste regels gebruikt.")
    if use_live:
        log(f"Live-modus: {len(documents)} documenten gaan naar de Claude API (model {args.model}).")
    results, live_count = process(documents, context, use_live, api_key, args.model, transport, log)
    data = {"meta": build_meta(results, live_count, args.model, args.documents, args.labels), "documenten": results}
    storage.write_results(args.output, data)
    storage.inject_into_page(args.page, data)
    flagged = sum(1 for result in results if result["meldingen"])
    log(f"{len(results)} documenten verwerkt ({data['meta']['bron_label']}); {flagged} met een of meer meldingen.")
    log(f"Resultaten geschreven naar {args.output} en ingesloten in {args.page}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
