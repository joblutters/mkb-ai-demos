"""Reading berichten.csv and reading/writing the results file that index.html loads."""
import csv
import json
from pathlib import Path

REQUIRED_COLUMNS = ("id", "kanaal", "ontvangen", "afzender", "contact", "onderwerp", "tekst")
JS_PREFIX = "window.KLANTCONTACT_DATA = "
JS_HEADER = ("// Klantcontact-assistent - resultaten (fictieve demodata). Gemaakt door: py -m pipeline\n"
             "// Niet met de hand aanpassen; alles na het =-teken is geldige JSON.\n")


def _read_csv(path):
    """Read a CSV file as a list of dicts. Accepts ';' (Dutch Excel) or ',' and an optional BOM."""
    with open(path, newline="", encoding="utf-8-sig") as handle:
        first_line = handle.readline()
        handle.seek(0)
        delimiter = ";" if first_line.count(";") >= first_line.count(",") else ","
        return list(csv.DictReader(handle, delimiter=delimiter))


def read_messages(path):
    """Read the customer messages. Raises ValueError with a clear text if the file is not usable."""
    rows = _read_csv(path)
    if not rows:
        raise ValueError(f"{path}: geen berichten gevonden")
    missing = [column for column in REQUIRED_COLUMNS if column not in rows[0]]
    if missing:
        raise ValueError(f"{path}: kolom(men) ontbreken: {', '.join(missing)}")
    messages = []
    for row in rows:
        # Windows tools save line breaks inside a cell as \r\n; we always work with \n.
        message = {column: (row[column] or "").replace("\r\n", "\n").strip() for column in REQUIRED_COLUMNS}
        message["id"] = int(message["id"])
        messages.append(message)
    return messages


def read_labels(path):
    """Read the hand-made labels: {id: {categorie, urgentie, naam, ordernummer}}. Empty cell = None."""
    labels = {}
    for row in _read_csv(path):
        labels[int(row["id"])] = {key: (value.strip() or None) for key, value in row.items() if key != "id"}
    return labels


def write_results(path, meta, results):
    """Write the results as a small JavaScript file, so the page can load it without a server."""
    data = {"meta": meta, "berichten": results}
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(JS_HEADER + JS_PREFIX + json.dumps(data, ensure_ascii=False, indent=1) + ";\n")


def read_results(path):
    """Read a results file back into a dict (used by the tests and the evaluation)."""
    content = Path(path).read_text(encoding="utf-8")
    start = content.index(JS_PREFIX) + len(JS_PREFIX)
    end = content.rindex("}") + 1
    return json.loads(content[start:end])
