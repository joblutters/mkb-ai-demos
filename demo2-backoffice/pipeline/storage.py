"""Reading documents and master data, writing the results and putting them inside index.html."""
import csv
import json
import re
from decimal import Decimal
from pathlib import Path

DATA_BEGIN = "/*DATA-BEGIN*/"
DATA_END = "/*DATA-EINDE*/"
JS_PREFIX = "window.BACKOFFICE_DATA = "


def read_documents(folder):
    """All .txt files in a folder, sorted by name. 'doc-07.txt' gets the id 'D07'."""
    documents = []
    for path in sorted(Path(folder).glob("*.txt")):
        number = re.search(r"(\d+)", path.stem)
        doc_id = f"D{int(number.group(1)):02d}" if number else path.stem
        text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").strip()
        documents.append({"id": doc_id, "bestand": path.name, "tekst": text})
    if not documents:
        raise ValueError(f"{folder}: geen documenten (.txt) gevonden")
    return documents


def _read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle, delimiter=";"))


def _amount(text):
    return Decimal(text.replace(".", "").replace(",", "."))


def read_suppliers(path):
    """{name: {"iban", "rekening", "inkooporder_verplicht"}} from leveranciers.csv."""
    return {row["naam"].strip(): {"iban": row["iban"].replace(" ", ""), "rekening": row["rekening"].strip(),
                                  "inkooporder_verplicht": row["inkooporder_verplicht"].strip().lower() == "ja"}
            for row in _read_csv(path)}


def read_purchase_orders(path):
    """{order number: {"leverancier", "bedrag_excl"}} from inkooporders.csv."""
    return {row["inkooporder"].strip(): {"leverancier": row["leverancier"].strip(),
                                         "bedrag_excl": _amount(row["bedrag_excl"])}
            for row in _read_csv(path)}


def read_labels(path):
    """{id: {"type", "meldingen": set of expected finding codes}} from a hand-labels file."""
    return {row["id"].strip(): {"type": row["type"].strip(),
                                "meldingen": set((row["verwachte_meldingen"] or "").split())}
            for row in _read_csv(path)}


def to_json(data):
    return json.dumps(data, ensure_ascii=False, indent=1)


def write_results(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(to_json(data) + "\n", encoding="utf-8", newline="\n")


def inject_into_page(page_path, data):
    """Replace the data block inside index.html, so the page works without any other file."""
    page_path = Path(page_path)
    html = page_path.read_text(encoding="utf-8")
    begin, end = html.find(DATA_BEGIN), html.find(DATA_END)
    if begin == -1 or end == -1 or end < begin:
        raise ValueError(f"{page_path}: de markeringen {DATA_BEGIN} en {DATA_END} ontbreken")
    # "</" inside a script block could end the block early, so it is written as "<\/".
    block = JS_PREFIX + to_json(data).replace("</", "<\\/") + ";"
    html = html[:begin + len(DATA_BEGIN)] + "\n" + block + "\n" + html[end:]
    page_path.write_text(html, encoding="utf-8", newline="\n")


def read_inlined(page_path):
    """Read the data block back out of index.html (used by the tests)."""
    html = Path(page_path).read_text(encoding="utf-8")
    block = html[html.index(DATA_BEGIN) + len(DATA_BEGIN):html.index(DATA_END)].strip()
    if not block.startswith(JS_PREFIX):
        return None
    return json.loads(block[len(JS_PREFIX):].rstrip(";").replace("<\\/", "</"))
