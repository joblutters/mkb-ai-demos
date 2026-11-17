"""Optional live mode: let Claude read a document through the Anthropic Messages API.

Standard library only (urllib). Only used with --live AND the environment variable ANTHROPIC_API_KEY.
The AI model only READS the document (type and fields). The checks and the booking line are
still made by our own code, so the calculations stay exact and explainable.

NOTE: this code path has NOT been run against the real API (no key was available while
building). The unit tests only check the request we build and how we read a response.
"""
import json
import os
import urllib.error
import urllib.request

from . import config

API_URL = "https://api.anthropic.com/v1/messages"
API_VERSION = "2026-10-21"
DEFAULT_MODEL = "claude-opus-5-5"
TIMEOUT_SECONDS = 120

_FIELD_LIST = "\n".join(
    f'- type "{doc_type}": ' + ", ".join(key for key, _ in config.FIELDS[doc_type])
    + (", btw_percentage" if doc_type != "afspraakverzoek" else "")
    for doc_type in ("inkoopfactuur", "orderformulier", "afspraakverzoek"))

SYSTEM_PROMPT = f"""You read incoming back office documents for {config.COMPANY_NAME}, a small Dutch installation company.
A human always reviews your work. Answer with one JSON object and nothing else:
{{"type": "...", "velden": {{...}}, "regels": [{{"aantal": 1, "omschrijving": "...", "bedrag": "0.00"}}]}}

"type" is one of: inkoopfactuur, orderformulier, afspraakverzoek, onbekend.
"velden" has exactly these keys for the type:
{_FIELD_LIST}

Rules:
- Use null when a value is not in the document. Never guess or calculate a missing value.
- Dates as YYYY-MM-DD. Amounts as plain numbers with a dot, for example "1250.00".
- Copy amounts exactly as printed, even if they do not add up. Our own code checks them.
- "akkoord" is "ja" only when the customer signed or agreed, otherwise null.
- "dagdeel" is "ochtend", "middag" or null. "iban" without spaces.
- "regels" are the line items (quantity, description, line total); use [] when there are none."""


class LiveError(Exception):
    """The live call failed or returned something unusable. The caller falls back to the rules."""


def get_api_key():
    return os.environ.get("ANTHROPIC_API_KEY") or None


def build_request(text, model=DEFAULT_MODEL):
    return {
        "model": model,
        "max_tokens": 16000,
        "system": SYSTEM_PROMPT,
        "output_config": {"effort": "low"},
        "messages": [{"role": "user", "content": "Document:\n\n" + text}],
    }


def build_headers(api_key):
    return {"content-type": "application/json", "x-api-key": api_key, "anthropic-version": API_VERSION}


def _http_post(url, headers, body):
    request = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST")
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return json.loads(response.read().decode("utf-8"))


def parse_response(payload):
    """Turn an API response into a record like parsing.extract() makes. Raises LiveError."""
    if payload.get("stop_reason") in ("refusal", "max_tokens"):
        raise LiveError(f"antwoord niet bruikbaar (stop_reason {payload.get('stop_reason')})")
    text = "".join(block.get("text", "") for block in payload.get("content", []) if block.get("type") == "text")
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        raise LiveError("geen JSON gevonden in het antwoord")
    try:
        data = json.loads(text[start:end + 1])
    except json.JSONDecodeError as error:
        raise LiveError(f"ongeldige JSON in het antwoord: {error}") from error
    doc_type = data.get("type")
    if doc_type not in config.TYPES:
        raise LiveError(f"onbekend soort document: {doc_type!r}")
    fields = data.get("velden")
    if not isinstance(fields, dict):
        raise LiveError("veld 'velden' ontbreekt")
    allowed = {key for key, _ in config.FIELDS[doc_type]} | {"btw_percentage"}
    clean = {key: (str(fields[key]).strip() or None) if fields.get(key) is not None else None for key in allowed}
    items = []
    for item in data.get("regels") or []:
        if isinstance(item, dict) and item.get("bedrag") is not None:
            items.append({"aantal": item.get("aantal") or 1, "omschrijving": str(item.get("omschrijving") or ""),
                          "bedrag": str(item["bedrag"])})
    return {"type": doc_type, "velden": clean, "regels": items}


def extract_live(text, api_key, model=DEFAULT_MODEL, transport=_http_post):
    """Read one document with Claude. `transport` can be replaced in tests (no network needed)."""
    try:
        payload = transport(API_URL, build_headers(api_key), build_request(text, model))
    except urllib.error.HTTPError as error:
        raise LiveError(f"API gaf foutcode {error.code}") from error
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as error:
        raise LiveError(f"geen verbinding met de API: {error}") from error
    return parse_response(payload)
