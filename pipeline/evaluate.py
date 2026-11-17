"""Compare pipeline results with hand-made labels, to see how often the pipeline is right."""

FIELDS = ("categorie", "urgentie", "naam", "ordernummer")


def _value(result, field):
    if field in ("naam", "ordernummer"):
        return result["gegevens"].get(field)
    return result.get(field)


def evaluate(results, labels):
    """Return {"total": n, "fields": {field: {"correct": n, "wrong": [(id, expected, got), ...]}}}.

    Only messages that have a label are counted.
    """
    report = {"total": 0, "fields": {field: {"correct": 0, "wrong": []} for field in FIELDS}}
    for result in results:
        label = labels.get(result["id"])
        if label is None:
            continue
        report["total"] += 1
        for field in FIELDS:
            expected, got = label.get(field), _value(result, field)
            if expected == got:
                report["fields"][field]["correct"] += 1
            else:
                report["fields"][field]["wrong"].append((result["id"], expected, got))
    return report


def format_report(report, title):
    """Human-readable Dutch text for the command line."""
    lines = [title]
    total = report["total"]
    for field in FIELDS:
        info = report["fields"][field]
        share = round(100 * info["correct"] / total) if total else 0
        lines.append(f"  {field:<12} {info['correct']:>2} van {total} goed ({share}%)")
        for message_id, expected, got in info["wrong"]:
            lines.append(f"      bericht {message_id}: handlabel = {expected!r}, pipeline = {got!r}")
    return "\n".join(lines)
