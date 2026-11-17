"""Optional live mode: let Claude analyse a message through the Anthropic Messages API.

Standard library only (urllib). This module is only used when the user asks for it with
--live AND the environment variable ANTHROPIC_API_KEY is set.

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

SYSTEM_PROMPT = f"""You are the inbox assistant of {config.COMPANY_NAME}, a small Dutch installation company
(central heating, heat pumps, air conditioning, plumbing). You prepare incoming customer messages
for a human employee, who always reviews your work before anything is sent.

For the message you receive, answer with one JSON object and nothing else, with exactly these keys:
- "categorie": one of {", ".join(config.CATEGORIES)}
- "urgentie": one of {", ".join(config.URGENCIES)}
- "naam": the customer's name, or null if it is not in the message
- "ordernummer": an order number (ZK-12345) or invoice number (F2026-1234) from the message, or null
- "datum": a date the customer mentions, as written, or null
- "reden": one short Dutch sentence explaining the category and urgency
- "actie": one or two short Dutch sentences telling the employee what to do next
- "concept": a draft reply in natural Dutch, or an empty string if no reply is needed (for example spam)

Rules for the draft reply:
- Formal ("u") for e-mail and contact form, informal ("je") for WhatsApp. Never guess a gender.
- Never promise exact times, prices or outcomes the company has not confirmed. Say who will contact the customer and when.
- A gas smell or carbon monoxide is always urgentie "hoog": give safety advice and mention 0800-9009.
- Only use facts from the message. Do not invent names, numbers or dates.
- End with: "Met vriendelijke groet,\\nKlantenservice {config.COMPANY_NAME}" (WhatsApp: "Groet, klantenservice Zuiderkroon")."""


class LiveError(Exception):
    """The live call failed or returned something unusable. The caller falls back to the rules."""


def get_api_key():
    """The API key from the environment, or None. Live mode is impossible without it."""
    return os.environ.get("ANTHROPIC_API_KEY") or None


def build_request(message, model=DEFAULT_MODEL):
    """The JSON body for one Messages API call."""
    user_text = (f"Kanaal: {message.get('kanaal', '')}\n"
                 f"Ontvangen: {message.get('ontvangen', '')}\n"
                 f"Afzender: {message.get('afzender', '')}\n"
                 f"Onderwerp: {message.get('onderwerp', '')}\n\n"
                 f"Bericht:\n{message.get('tekst', '')}")
    return {
        "model": model,
        "max_tokens": 16000,
        "system": SYSTEM_PROMPT,
        "output_config": {"effort": "low"},
        "messages": [{"role": "user", "content": user_text}],
    }


def build_headers(api_key):
    return {"content-type": "application/json", "x-api-key": api_key, "anthropic-version": API_VERSION}


def _http_post(url, headers, body):
    """Send the request and return the decoded JSON response."""
    request = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST")
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return json.loads(response.read().decode("utf-8"))


def parse_response(payload):
    """Turn an API response into the same analysis dict the rules produce. Raises LiveError."""
    if payload.get("stop_reason") == "refusal":
        raise LiveError("het model heeft dit bericht geweigerd")
    if payload.get("stop_reason") == "max_tokens":
        raise LiveError("het antwoord is afgekapt (max_tokens)")
    text = "".join(block.get("text", "") for block in payload.get("content", []) if block.get("type") == "text")
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        raise LiveError("geen JSON gevonden in het antwoord")
    try:
        data = json.loads(text[start:end + 1])
    except json.JSONDecodeError as error:
        raise LiveError(f"ongeldige JSON in het antwoord: {error}") from error
    if data.get("categorie") not in config.CATEGORIES:
        raise LiveError(f"onbekende categorie: {data.get('categorie')!r}")
    if data.get("urgentie") not in config.URGENCIES:
        raise LiveError(f"onbekende urgentie: {data.get('urgentie')!r}")
    for key in ("reden", "actie", "concept"):
        if not isinstance(data.get(key), str):
            raise LiveError(f"veld ontbreekt of is geen tekst: {key}")
    return {
        "categorie": data["categorie"],
        "urgentie": data["urgentie"],
        "gegevens": {key: (data.get(key) or None) for key in ("naam", "ordernummer", "datum")},
        "reden": data["reden"],
        "actie": data["actie"],
        "concept": data["concept"],
    }


def analyse_live(message, api_key, model=DEFAULT_MODEL, transport=_http_post):
    """Analyse one message with Claude. `transport` can be replaced in tests (no network needed)."""
    try:
        payload = transport(API_URL, build_headers(api_key), build_request(message, model))
    except urllib.error.HTTPError as error:
        raise LiveError(f"API gaf foutcode {error.code}") from error
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as error:
        raise LiveError(f"geen verbinding met de API: {error}") from error
    return parse_response(payload)
