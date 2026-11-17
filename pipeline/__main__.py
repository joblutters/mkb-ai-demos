"""Command line entry point.

    py -m pipeline              rule-based run: data/berichten.csv -> data/resultaten.js
    py -m pipeline --evaluate   compare the rules with the hand-made labels, write nothing
    py -m pipeline --live       use the Claude API (only if ANTHROPIC_API_KEY is set)
"""
import argparse
import os
import sys
from datetime import datetime

from . import config, drafts, evaluate, live, rules, storage


def analyse_with_rules(message):
    """Full rule-based result for one message: analysis + action + draft reply."""
    analysis = rules.analyse(message)
    action, reply = drafts.build(message, analysis)
    return {
        "categorie": analysis["categorie"],
        "urgentie": analysis["urgentie"],
        "gegevens": analysis["gegevens"],
        "onzeker": analysis["onzeker"],
        "reden": analysis["reden"],
        "actie": action,
        "concept": reply,
        "bron": "regels",
    }


def process(messages, use_live=False, api_key=None, model=live.DEFAULT_MODEL, transport=None, log=print):
    """Analyse all messages. Returns (results, number_of_live_results).

    In live mode every message that fails falls back to the rules, so there is always a result.
    """
    results, live_count = [], 0
    for message in messages:
        result = None
        if use_live:
            try:
                kwargs = {"transport": transport} if transport else {}
                result = live.analyse_live(message, api_key, model, **kwargs)
                result["bron"] = "claude"
                result["onzeker"] = False  # the live mode does not report uncertainty
                live_count += 1
            except live.LiveError as error:
                log(f"  bericht {message['id']}: live-modus mislukt ({error}); vaste regels gebruikt")
        if result is None:
            result = analyse_with_rules(message)
        results.append({**message, **result})
    return results, live_count


def build_meta(total, live_count, model):
    if live_count == 0:
        source, label = "regels", "Regelgebaseerde pipeline (vaste regels en tekstblokken, geen AI-model)"
    elif live_count == total:
        source, label = "claude", f"Claude API, live-modus (model {model})"
    else:
        source, label = "gemengd", f"Claude API voor {live_count} van {total} berichten, vaste regels voor de rest"
    return {
        "bedrijf": config.COMPANY_NAME,
        "plaats": config.COMPANY_PLACE,
        "modus": "demo",
        "bron": source,
        "bron_label": label,
        "gegenereerd_op": datetime.now().strftime("%Y-%m-%dT%H:%M"),
    }


def _summary(report):
    """Compact version of an evaluation report, for the page: totals and number correct per field."""
    summary = {"totaal": report["total"]}
    summary.update({field: info["correct"] for field, info in report["fields"].items()})
    return summary


def quality(results, input_path, labels_path):
    """How often the analysis matches the hand-made labels: demo set and control set.

    The demo set is only scored when the standard input file is used (the labels belong to it).
    The control set is always scored with the rules, because it exists to check the rules.
    """
    scores = {}
    same_input = os.path.abspath(input_path) == os.path.abspath(config.DEFAULT_INPUT)
    if same_input and os.path.exists(labels_path):
        scores["demoset"] = _summary(evaluate.evaluate(results, storage.read_labels(labels_path)))
    if os.path.exists(config.CONTROL_INPUT) and os.path.exists(config.CONTROL_LABELS):
        control_results, _ = process(storage.read_messages(config.CONTROL_INPUT))
        scores["controleset"] = _summary(
            evaluate.evaluate(control_results, storage.read_labels(config.CONTROL_LABELS)))
    return scores


def main(argv=None, transport=None, log=print):
    parser = argparse.ArgumentParser(prog="py -m pipeline", description="Klantcontact-assistent: berichten analyseren.")
    parser.add_argument("--input", default=str(config.DEFAULT_INPUT), help="CSV met berichten")
    parser.add_argument("--output", default=str(config.DEFAULT_OUTPUT), help="resultatenbestand voor index.html")
    parser.add_argument("--labels", default=str(config.DEFAULT_LABELS), help="CSV met handlabels (voor --evaluate)")
    parser.add_argument("--live", action="store_true", help="gebruik de Claude API (vereist ANTHROPIC_API_KEY)")
    parser.add_argument("--evaluate", action="store_true", help="vergelijk de vaste regels met de handlabels")
    parser.add_argument("--model", default=os.environ.get("KLANTCONTACT_MODEL", live.DEFAULT_MODEL),
                        help="model voor de live-modus")
    args = parser.parse_args(argv)

    try:
        messages = storage.read_messages(args.input)
    except (OSError, ValueError) as error:
        log(f"Fout bij het lezen van de berichten: {error}")
        return 1

    if args.evaluate:
        results, _ = process(messages, log=log)
        try:
            labels = storage.read_labels(args.labels)
        except OSError as error:
            log(f"Fout bij het lezen van de handlabels: {error}")
            return 1
        log(evaluate.format_report(evaluate.evaluate(results, labels),
                                   "DEMOSET: de berichten waarop de vaste regels zijn afgesteld"))
        if os.path.exists(config.CONTROL_INPUT) and os.path.exists(config.CONTROL_LABELS):
            control_results, _ = process(storage.read_messages(config.CONTROL_INPUT), log=log)
            log("")
            log(evaluate.format_report(
                evaluate.evaluate(control_results, storage.read_labels(config.CONTROL_LABELS)),
                "CONTROLESET: nieuwe berichten die de regels nooit hebben gezien (eerlijkste graadmeter)"))
        return 0

    api_key = live.get_api_key()
    use_live = args.live and api_key is not None
    if args.live and api_key is None:
        log("ANTHROPIC_API_KEY is niet ingesteld: live-modus overgeslagen, vaste regels gebruikt.")
    if use_live:
        log(f"Live-modus: {len(messages)} berichten gaan naar de Claude API (model {args.model}).")
    results, live_count = process(messages, use_live, api_key, args.model, transport, log)
    meta = build_meta(len(results), live_count, args.model)
    meta["kwaliteit"] = quality(results, args.input, args.labels)
    storage.write_results(args.output, meta, results)
    log(f"{len(results)} berichten verwerkt ({meta['bron_label']}).")
    log(f"Resultaten geschreven naar {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
