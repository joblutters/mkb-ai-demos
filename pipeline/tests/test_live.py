"""Tests for the live mode WITHOUT calling the real API: the network call is replaced by a fake.

These tests prove that we build a sensible request and read a response correctly.
They do NOT prove that the real API accepts the request: that needs a run with a real key.
"""
import json
import os
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

from pipeline import live, storage
from pipeline.__main__ import main, process

MESSAGE = {"id": 7, "kanaal": "email", "ontvangen": "2026-11-16T09:00", "afzender": "Jan Smit",
           "contact": "", "onderwerp": "Storing", "tekst": "Geen verwarming sinds vanochtend. Opdracht ZK-41872."}
GOOD_ANSWER = {"categorie": "storing", "urgentie": "hoog", "naam": "Jan Smit", "ordernummer": "ZK-41872",
               "datum": "vanochtend", "reden": "Geen verwarming.", "actie": "Monteur sturen.",
               "concept": "Beste Jan Smit,\n\nWe komen vandaag."}


def api_response(answer, stop_reason="end_turn", fenced=False):
    text = json.dumps(answer, ensure_ascii=False)
    if fenced:
        text = "```json\n" + text + "\n```"
    return {"content": [{"type": "thinking", "thinking": ""}, {"type": "text", "text": text}],
            "stop_reason": stop_reason}


class RequestTests(unittest.TestCase):
    def test_request_body(self):
        body = live.build_request(MESSAGE, "claude-opus-5-5")
        self.assertEqual(body["model"], "claude-opus-5-5")
        self.assertEqual(body["messages"][0]["role"], "user")
        self.assertIn("Geen verwarming", body["messages"][0]["content"])
        self.assertIn("categorie", body["system"])
        self.assertGreater(body["max_tokens"], 0)
        # Sampling parameters are rejected by current models, so we must not send them.
        for forbidden in ("temperature", "top_p", "top_k"):
            self.assertNotIn(forbidden, body)
        json.dumps(body)  # must be serialisable

    def test_headers(self):
        headers = live.build_headers("test-key")
        self.assertEqual(headers["x-api-key"], "test-key")
        self.assertEqual(headers["anthropic-version"], live.API_VERSION)

    def test_no_key_in_environment(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("ANTHROPIC_API_KEY", None)
            self.assertIsNone(live.get_api_key())


class ParseTests(unittest.TestCase):
    def test_good_answer(self):
        result = live.parse_response(api_response(GOOD_ANSWER))
        self.assertEqual(result["categorie"], "storing")
        self.assertEqual(result["gegevens"], {"naam": "Jan Smit", "ordernummer": "ZK-41872", "datum": "vanochtend"})
        self.assertTrue(result["concept"].startswith("Beste Jan Smit"))

    def test_answer_inside_code_fence(self):
        self.assertEqual(live.parse_response(api_response(GOOD_ANSWER, fenced=True))["urgentie"], "hoog")

    def test_unusable_answers_raise_live_error(self):
        bad_cases = {
            "unknown category": api_response({**GOOD_ANSWER, "categorie": "iets anders"}),
            "unknown urgency": api_response({**GOOD_ANSWER, "urgentie": "zeer hoog"}),
            "missing reply": api_response({key: value for key, value in GOOD_ANSWER.items() if key != "concept"}),
            "no json": {"content": [{"type": "text", "text": "Sorry, dat lukt niet."}], "stop_reason": "end_turn"},
            "refusal": api_response(GOOD_ANSWER, stop_reason="refusal"),
            "cut off": api_response(GOOD_ANSWER, stop_reason="max_tokens"),
        }
        for name, payload in bad_cases.items():
            with self.subTest(case=name):
                with self.assertRaises(live.LiveError):
                    live.parse_response(payload)


class AnalyseLiveTests(unittest.TestCase):
    def test_uses_transport_and_returns_analysis(self):
        calls = []

        def fake_transport(url, headers, body):
            calls.append((url, headers, body))
            return api_response(GOOD_ANSWER)

        result = live.analyse_live(MESSAGE, "test-key", transport=fake_transport)
        self.assertEqual(result["actie"], "Monteur sturen.")
        self.assertEqual(calls[0][0], live.API_URL)
        self.assertEqual(calls[0][1]["x-api-key"], "test-key")

    def test_network_problems_become_live_error(self):
        def http_error(url, headers, body):
            raise urllib.error.HTTPError(url, 401, "Unauthorized", None, None)

        def no_connection(url, headers, body):
            raise urllib.error.URLError("no route")

        for transport in (http_error, no_connection):
            with self.assertRaises(live.LiveError):
                live.analyse_live(MESSAGE, "test-key", transport=transport)


class FallbackTests(unittest.TestCase):
    def test_failed_message_falls_back_to_rules(self):
        def flaky_transport(url, headers, body):
            if "ZK-41872" in body["messages"][0]["content"]:
                return api_response(GOOD_ANSWER)
            raise urllib.error.URLError("no route")

        second = {**MESSAGE, "id": 8, "tekst": "Graag een offerte voor een airco."}
        log = []
        results, live_count = process([MESSAGE, second], use_live=True, api_key="test-key",
                                      transport=flaky_transport, log=log.append)
        self.assertEqual(live_count, 1)
        self.assertEqual([result["bron"] for result in results], ["claude", "regels"])
        self.assertEqual(results[1]["categorie"], "offerte")
        self.assertIn("bericht 8", log[0])

    def test_main_in_live_mode_with_fake_transport(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "resultaten.js"
            with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}):
                code = main(["--live", "--output", str(output)],
                            transport=lambda url, headers, body: api_response(GOOD_ANSWER), log=lambda line: None)
            self.assertEqual(code, 0)
            data = storage.read_results(output)
            self.assertEqual(data["meta"]["bron"], "claude")
            self.assertEqual(len(data["berichten"]), 40)


if __name__ == "__main__":
    unittest.main()
