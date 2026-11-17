"""Compare pipeline results with hand-made labels: is the type right, and are the right problems flagged?"""


def evaluate(results, labels):
    """Return a report dict. Only documents that have a label are counted.

    - type_goed: documents where the detected type equals the label
    - verwacht: number of problems a human marked
    - gevonden: how many of those the pipeline flagged
    - gemist: [(document id, code)] marked by the human but not flagged
    - vals_alarm: [(document id, code)] flagged by the pipeline but not marked by the human
    """
    report = {"totaal": 0, "type_goed": 0, "type_fout": [], "verwacht": 0, "gevonden": 0, "gemist": [], "vals_alarm": []}
    for result in results:
        label = labels.get(result["id"])
        if label is None:
            continue
        report["totaal"] += 1
        if result["type"] == label["type"]:
            report["type_goed"] += 1
        else:
            report["type_fout"].append((result["id"], label["type"], result["type"]))
        flagged = {item["code"] for item in result["meldingen"]}
        report["verwacht"] += len(label["meldingen"])
        report["gevonden"] += len(label["meldingen"] & flagged)
        report["gemist"] += [(result["id"], code) for code in sorted(label["meldingen"] - flagged)]
        report["vals_alarm"] += [(result["id"], code) for code in sorted(flagged - label["meldingen"])]
    return report


def summary(report):
    """Compact numbers for the page."""
    return {"totaal": report["totaal"], "type_goed": report["type_goed"], "verwacht": report["verwacht"],
            "gevonden": report["gevonden"], "gemist": len(report["gemist"]), "vals_alarm": len(report["vals_alarm"])}


def format_report(report, title):
    """Human-readable Dutch text for the command line."""
    lines = [title,
             f"  soort document goed   {report['type_goed']} van {report['totaal']}",
             f"  afwijkingen gevonden  {report['gevonden']} van {report['verwacht']}",
             f"  gemist                {len(report['gemist'])}",
             f"  vals alarm            {len(report['vals_alarm'])}"]
    lines += [f"      {doc_id}: soort volgens handlabel = {expected}, pipeline = {got}"
              for doc_id, expected, got in report["type_fout"]]
    lines += [f"      {doc_id}: gemist: {code}" for doc_id, code in report["gemist"]]
    lines += [f"      {doc_id}: vals alarm: {code}" for doc_id, code in report["vals_alarm"]]
    return "\n".join(lines)
