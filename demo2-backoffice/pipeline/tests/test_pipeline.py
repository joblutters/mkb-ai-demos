"""Tests for the back office pipeline. No API key or network needed."""
import json
import os
import tempfile
import unittest
import urllib.error
from datetime import date
from decimal import Decimal
from pathlib import Path
from unittest import mock

from pipeline import booking, checks, config, evaluate, live, parsing, storage
from pipeline.__main__ import build_result, load_context, main, process

SUPPLIERS = {"Testgroothandel": {"iban": "NL00FICT0000000001", "rekening": "7000 Inkoop materialen",
                                 "inkooporder_verplicht": True}}
ORDERS = {"PO-1000": {"leverancier": "Testgroothandel", "bedrag_excl": Decimal("100.00")}}

INVOICE = """Testgroothandel (fictief)
FACTUUR
Factuurnummer: T-1
Factuurdatum: 10-11-2026
Inkooporder: PO-1000

2 x Onderdeel à € 50,00   € 100,00

Subtotaal: € 100,00
BTW 21%: € 21,00
Totaal incl. BTW: € 121,00
IBAN: NL00 FICT 0000 0000 01
"""
ORDER = """ORDERFORMULIER
Opdrachtnummer: ZK-50001
Datum: 10-11-2026
Klant: P. Test
Adres: Teststraat 1, Markhoven
Werkzaamheden: Onderhoud cv-ketel

1 x Onderhoudsbeurt à € 100,00   € 100,00

Subtotaal: € 100,00
BTW 21%: € 21,00
Totaal incl. BTW: € 121,00
Uitvoerdatum: 20-11-2026
Akkoord klant: ja
"""
APPOINTMENT = """AFSPRAAKVERZOEK
Ontvangen: 16-11-2026
Naam: Test Persoon
Adres: Teststraat 2, Markhoven
Telefoon: 06 00000099
Soort werk: Installatie airco
Gewenste datum: 24-11-2026
Dagdeel: ochtend
"""
MINIMAL_PAGE = "<html><script>\n/*DATA-BEGIN*/\nwindow.BACKOFFICE_DATA = null;\n/*DATA-EINDE*/\n</script></html>"


def new_context():
    return checks.new_context(SUPPLIERS, ORDERS)


def analyse(text, context=None):
    record = parsing.extract(text, list(SUPPLIERS))
    return record, checks.check(record, context or new_context(), "T01")


def codes(text, context=None):
    return [item["code"] for item in analyse(text, context)[1]]


def forbidden_transport(*args, **kwargs):
    raise AssertionError("the network must not be used in this test")


class ParsingTests(unittest.TestCase):
    def test_document_types(self):
        self.assertEqual(parsing.detect_type(INVOICE), "inkoopfactuur")
        self.assertEqual(parsing.detect_type(ORDER), "orderformulier")
        self.assertEqual(parsing.detect_type(APPOINTMENT), "afspraakverzoek")
        self.assertEqual(parsing.detect_type("Fijne feestdagen gewenst!"), "onbekend")

    def test_amounts_and_dates(self):
        self.assertEqual(parsing.parse_amount("€ 1.250,00"), Decimal("1250.00"))
        self.assertEqual(parsing.parse_amount("Netto 842,50"), Decimal("842.50"))
        self.assertIsNone(parsing.parse_amount("geen bedrag"))
        self.assertEqual(parsing.parse_date("12-11-2026"), date(2026, 11, 12))
        self.assertEqual(parsing.parse_date("11 november 2026"), date(2026, 11, 11))
        self.assertEqual(parsing.parse_date("op 27 november in de middag"), date(2026, 11, 27))
        self.assertIsNone(parsing.parse_date("31-02-2026"))
        self.assertIsNone(parsing.parse_date("zo snel mogelijk"))

    def test_invoice_fields(self):
        fields = analyse(INVOICE)[0]["velden"]
        self.assertEqual(fields["leverancier"], "Testgroothandel")
        self.assertEqual(fields["factuurnummer"], "T-1")
        self.assertEqual(fields["factuurdatum"], "2026-11-10")
        self.assertEqual(fields["inkooporder"], "PO-1000")
        self.assertEqual((fields["bedrag_excl"], fields["btw_bedrag"], fields["bedrag_incl"]), ("100.00", "21.00", "121.00"))
        self.assertEqual(fields["iban"], "NL00FICT0000000001")
        self.assertEqual(fields["btw_percentage"], "21")

    def test_other_invoice_layouts(self):
        text = "Testgroothandel\nFactuurnr. AB-77\nDatum: 13-11-2026\nNetto bedrag   100,00\nBtw (21%)   21,00\nTotaal te voldoen   121,00\n"
        fields = parsing.extract(text, list(SUPPLIERS))["velden"]
        self.assertEqual(fields["factuurnummer"], "AB-77")
        self.assertEqual(fields["bedrag_incl"], "121.00")
        self.assertEqual(parsing.extract("X\nFactuur WS-10277\nDatum factuur: 09-11-2026\n")["velden"]["factuurnummer"], "WS-10277")

    def test_empty_label_does_not_take_the_next_line(self):
        text = ORDER.replace("Adres: Teststraat 1, Markhoven", "Adres:")
        self.assertIsNone(parsing.extract(text)["velden"]["adres"])

    def test_order_and_appointment_fields(self):
        order = analyse(ORDER)[0]["velden"]
        self.assertEqual((order["opdrachtnummer"], order["klant"], order["akkoord"]), ("ZK-50001", "P. Test", "ja"))
        self.assertEqual((order["orderdatum"], order["uitvoerdatum"]), ("2026-11-10", "2026-11-20"))
        appointment = analyse(APPOINTMENT)[0]["velden"]
        self.assertEqual((appointment["naam"], appointment["gewenste_datum"], appointment["dagdeel"]),
                         ("Test Persoon", "2026-11-24", "ochtend"))

    def test_free_text_appointment(self):
        text = ("Van: Test Persoon <test@voorbeeld.example>\nOntvangen: 16-11-2026\nOnderwerp: Afspraak onderhoud\n\n"
                "Graag een afspraak op 27 november in de middag. Ons adres is Teststraat 3 in Markhoven.\n")
        record, findings = analyse(text)
        fields = record["velden"]
        self.assertEqual((fields["naam"], fields["contact"]), ("Test Persoon", "test@voorbeeld.example"))
        self.assertEqual((fields["gewenste_datum"], fields["dagdeel"]), ("2026-11-27", "middag"))
        self.assertEqual(fields["adres"], "Teststraat 3 in Markhoven")
        self.assertEqual(findings, [])


class CheckTests(unittest.TestCase):
    def test_clean_documents_have_no_findings(self):
        for text in (INVOICE, ORDER, APPOINTMENT):
            self.assertEqual(codes(text), [])

    def test_invoice_problems(self):
        cases = {
            "iban_wijkt_af": INVOICE.replace("0000 0000 01", "0000 0009 99"),
            "totaal_klopt_niet": INVOICE.replace("€ 121,00", "€ 131,00"),
            "btw_klopt_niet": INVOICE.replace("BTW 21%: € 21,00", "BTW 21%: € 25,00").replace("€ 121,00", "€ 125,00"),
            "bedrag_wijkt_af_van_inkooporder": INVOICE.replace("PO-1000", "PO-1000").replace("€ 100,00", "€ 200,00")
                                                      .replace("€ 50,00", "€ 100,00").replace("€ 21,00", "€ 42,00")
                                                      .replace("€ 121,00", "€ 242,00"),
            "inkooporder_onbekend": INVOICE.replace("PO-1000", "PO-9999"),
            "inkooporder_ontbreekt": INVOICE.replace("Inkooporder: PO-1000\n", ""),
            "factuurnummer_ontbreekt": INVOICE.replace("Factuurnummer: T-1\n", ""),
            "iban_ontbreekt": INVOICE.replace("IBAN: NL00 FICT 0000 0000 01\n", ""),
            "regels_tellen_niet_op": INVOICE.replace("2 x Onderdeel à € 50,00   € 100,00", "2 x Onderdeel à € 60,00   € 120,00"),
            "leverancier_onbekend": INVOICE.replace("Testgroothandel", "Andere Firma").replace("Inkooporder: PO-1000\n", ""),
        }
        for code, text in cases.items():
            with self.subTest(code=code):
                self.assertEqual(codes(text), [code])

    def test_low_vat_rate_is_an_attention_point(self):
        text = INVOICE.replace("BTW 21%: € 21,00", "BTW 9%: € 9,00").replace("€ 121,00", "€ 109,00")
        findings = analyse(text)[1]
        self.assertEqual([(item["code"], item["soort"]) for item in findings], [("laag_btw_tarief", "let_op")])

    def test_duplicate_invoice_is_found_on_second_document(self):
        context = new_context()
        self.assertEqual(codes(INVOICE, context), [])
        record = parsing.extract(INVOICE, list(SUPPLIERS))
        second = checks.check(record, context, "T02")
        self.assertEqual([item["code"] for item in second], ["dubbele_factuur"])
        self.assertIn("T01", second[0]["tekst"])

    def test_order_problems(self):
        self.assertEqual(codes(ORDER.replace("Akkoord klant: ja", "Akkoord klant: (nog niet getekend)")), ["akkoord_ontbreekt"])
        self.assertEqual(codes(ORDER.replace("Opdrachtnummer: ZK-50001", "Opdrachtnummer:")), ["opdrachtnummer_ontbreekt"])
        self.assertEqual(codes(ORDER.replace("Uitvoerdatum: 20-11-2026", "Uitvoerdatum: 05-11-2026")), ["uitvoerdatum_voor_orderdatum"])

    def test_appointment_problems(self):
        self.assertEqual(codes(APPOINTMENT.replace("24-11-2026", "22-11-2026")), ["datum_op_zondag"])
        self.assertEqual(codes(APPOINTMENT.replace("24-11-2026", "10-11-2026")), ["datum_in_verleden"])
        self.assertEqual(codes(APPOINTMENT.replace("24-11-2026", "zo snel mogelijk")), ["datum_ontbreekt"])
        self.assertEqual(codes(APPOINTMENT.replace("Telefoon: 06 00000099", "Telefoon:")), ["contact_ontbreekt"])

    def test_conflicts_are_listed_first(self):
        text = INVOICE.replace("Factuurnummer: T-1\n", "").replace("0000 0000 01", "0000 0009 99")
        self.assertEqual([item["soort"] for item in analyse(text)[1]], ["conflict", "ontbreekt"])

    def test_unknown_document_gets_one_attention_point(self):
        self.assertEqual(codes("Fijne feestdagen gewenst!"), ["type_onbekend"])


class BookingTests(unittest.TestCase):
    def line(self, text):
        record = parsing.extract(text, list(SUPPLIERS))
        return {item["sleutel"]: item["waarde"] for item in booking.propose(record, new_context())}

    def test_invoice_booking_line(self):
        line = self.line(INVOICE)
        self.assertEqual(line["dagboek"], "Inkoop")
        self.assertEqual(line["rekening"], "7000 Inkoop materialen")
        self.assertEqual(line["tegenrekening"], "1600 Crediteuren")
        self.assertEqual((line["bedrag_excl"], line["btw_bedrag"], line["bedrag_incl"]), ("100,00", "21,00", "121,00"))
        self.assertEqual((line["btw_code"], line["datum"], line["referentie"]), ("I21", "10-11-2026", "T-1"))

    def test_unknown_supplier_gets_no_ledger_account(self):
        text = INVOICE.replace("Testgroothandel", "Andere Firma")
        self.assertEqual(self.line(text)["rekening"], "")

    def test_order_and_appointment_lines(self):
        order = self.line(ORDER)
        self.assertEqual((order["dagboek"], order["rekening"], order["btw_code"]), ("Verkooporders", "8100 Omzet onderhoud", "V21"))
        appointment = self.line(APPOINTMENT)
        self.assertEqual((appointment["tijdvak"], appointment["duur"], appointment["datum"]), ("08:00-12:00", "4 uur", "24-11-2026"))
        unknown_part = self.line(APPOINTMENT.replace("Dagdeel: ochtend", "Dagdeel: maakt niet uit"))
        self.assertEqual(unknown_part["tijdvak"], "nog te bepalen")


class StorageAndCliTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.page = self.tmp / "index.html"
        self.page.write_text(MINIMAL_PAGE, encoding="utf-8")
        self.output = self.tmp / "resultaten.json"

    def run_main(self, *args, env=None, transport=None):
        lines = []
        with mock.patch.dict(os.environ, env or {}, clear=False):
            if env is None:
                os.environ.pop("ANTHROPIC_API_KEY", None)
            code = main(["--output", str(self.output), "--page", str(self.page), *args], transport=transport, log=lines.append)
        return code, "\n".join(lines)

    def test_data_block_round_trip_survives_script_tags(self):
        data = {"documenten": [{"tekst": 'Lastig: </script> en "quotes" en € en };'}]}
        storage.inject_into_page(self.page, data)
        html = self.page.read_text(encoding="utf-8")
        self.assertEqual(html.count("</script>"), 1)
        self.assertEqual(storage.read_inlined(self.page), data)
        storage.inject_into_page(self.page, {"documenten": []})  # a second run replaces the block
        self.assertEqual(storage.read_inlined(self.page), {"documenten": []})

    def test_page_without_markers_is_refused(self):
        self.page.write_text("<html></html>", encoding="utf-8")
        with self.assertRaises(ValueError):
            storage.inject_into_page(self.page, {})

    def test_default_run_writes_25_rule_based_results(self):
        code, _ = self.run_main(transport=forbidden_transport)
        self.assertEqual(code, 0)
        data = json.loads(self.output.read_text(encoding="utf-8"))
        self.assertEqual(len(data["documenten"]), 25)
        self.assertEqual(data["meta"]["bron"], "regels")
        self.assertEqual(storage.read_inlined(self.page), data)

    def test_live_without_key_and_key_without_live_never_use_the_network(self):
        code, text = self.run_main("--live", transport=forbidden_transport)
        self.assertEqual(code, 0)
        self.assertIn("ANTHROPIC_API_KEY is niet ingesteld", text)
        code, _ = self.run_main(env={"ANTHROPIC_API_KEY": "test-key"}, transport=forbidden_transport)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(self.output.read_text(encoding="utf-8"))["meta"]["bron"], "regels")

    def test_evaluate_prints_report_and_writes_nothing(self):
        code, text = self.run_main("--evaluate")
        self.assertEqual(code, 0)
        self.assertIn("afwijkingen gevonden", text)
        self.assertFalse(self.output.exists())

    def test_missing_documents_folder_returns_error_code(self):
        code, text = self.run_main("--documents", str(self.tmp / "bestaat-niet"))
        self.assertEqual(code, 1)
        self.assertIn("Fout", text)


class EvaluateTests(unittest.TestCase):
    def test_counts_found_missed_and_false_alarms(self):
        results = [{"id": "A", "type": "inkoopfactuur", "meldingen": [{"code": "x"}, {"code": "extra"}]},
                   {"id": "B", "type": "onbekend", "meldingen": []},
                   {"id": "C", "type": "orderformulier", "meldingen": []}]
        labels = {"A": {"type": "inkoopfactuur", "meldingen": {"x"}}, "B": {"type": "orderformulier", "meldingen": {"y"}}}
        report = evaluate.evaluate(results, labels)
        self.assertEqual((report["totaal"], report["type_goed"], report["verwacht"], report["gevonden"]), (2, 1, 2, 1))
        self.assertEqual(report["gemist"], [("B", "y")])
        self.assertEqual(report["vals_alarm"], [("A", "extra")])
        self.assertIn("1 van 2", evaluate.format_report(report, "Test"))


class DatasetTests(unittest.TestCase):
    """Checks on the 25 demo documents and the files that are committed."""

    @classmethod
    def setUpClass(cls):
        cls.results, _ = process(storage.read_documents(config.DOCUMENTS_DIR), load_context())

    def test_rules_match_the_hand_labels_on_the_demo_set(self):
        report = evaluate.evaluate(self.results, storage.read_labels(config.LABELS_FILE))
        self.assertEqual(report["totaal"], 25)
        self.assertEqual(report["type_goed"], 25)
        self.assertEqual((report["gemist"], report["vals_alarm"]), ([], []))

    def test_every_result_has_fields_and_a_booking_line(self):
        for result in self.results:
            with self.subTest(id=result["id"]):
                self.assertIn(result["type"], ("inkoopfactuur", "orderformulier", "afspraakverzoek"))
                self.assertTrue(result["velden"] and result["boeking"] and result["titel"])
                for item in result["meldingen"]:
                    self.assertIn(item["soort"], ("conflict", "ontbreekt", "let_op"))

    def test_page_and_json_file_contain_exactly_the_pipeline_output(self):
        inlined = storage.read_inlined(config.PAGE_FILE)
        self.assertIsNotNone(inlined, "index.html contains no data; run: py -m pipeline")
        self.assertEqual(inlined, json.loads(config.RESULTS_FILE.read_text(encoding="utf-8")))
        if inlined["meta"]["bron"] != "regels":
            self.skipTest("the committed data was not made in rule-based mode")
        self.assertEqual(inlined["documenten"], self.results)


class LiveTests(unittest.TestCase):
    """Live mode WITHOUT the real API: the network call is replaced by a fake."""

    ANSWER = {"type": "inkoopfactuur",
              "velden": {"leverancier": "Testgroothandel", "factuurnummer": "T-1", "factuurdatum": "2026-11-10",
                         "inkooporder": "PO-1000", "bedrag_excl": "100.00", "btw_bedrag": "21.00", "bedrag_incl": "121.00",
                         "iban": "NL00FICT0000000999", "btw_percentage": 21},
              "regels": [{"aantal": 2, "omschrijving": "Onderdeel", "bedrag": "100.00"}]}

    @staticmethod
    def response(answer, stop_reason="end_turn"):
        return {"content": [{"type": "thinking", "thinking": ""},
                            {"type": "text", "text": "```json\n" + json.dumps(answer) + "\n```"}],
                "stop_reason": stop_reason}

    def test_request_shape(self):
        body = live.build_request(INVOICE)
        self.assertEqual(body["model"], live.DEFAULT_MODEL)
        self.assertIn("FACTUUR", body["messages"][0]["content"])
        for forbidden in ("temperature", "top_p", "top_k"):
            self.assertNotIn(forbidden, body)
        json.dumps(body)
        self.assertEqual(live.build_headers("k")["anthropic-version"], live.API_VERSION)

    def test_good_answer_becomes_a_record(self):
        record = live.parse_response(self.response(self.ANSWER))
        self.assertEqual(record["type"], "inkoopfactuur")
        self.assertEqual(record["velden"]["btw_percentage"], "21")
        self.assertEqual(record["regels"][0]["bedrag"], "100.00")

    def test_unusable_answers_raise_live_error(self):
        bad = (self.response({**self.ANSWER, "type": "brief"}), self.response({"type": "inkoopfactuur"}),
               self.response(self.ANSWER, stop_reason="refusal"),
               {"content": [{"type": "text", "text": "geen json"}], "stop_reason": "end_turn"})
        for payload in bad:
            with self.assertRaises(live.LiveError):
                live.parse_response(payload)

    def test_our_own_checks_run_on_what_the_model_read(self):
        record = live.extract_live(INVOICE, "test-key", transport=lambda url, headers, body: self.response(self.ANSWER))
        result = build_result({"id": "T01", "bestand": "t.txt", "tekst": INVOICE}, record, new_context(), "claude")
        self.assertEqual([item["code"] for item in result["meldingen"]], ["iban_wijkt_af"])

    def test_failed_document_falls_back_to_rules(self):
        def no_connection(url, headers, body):
            raise urllib.error.URLError("no route")

        log = []
        results, live_count = process([{"id": "T01", "bestand": "t.txt", "tekst": INVOICE}], new_context(), use_live=True,
                                      api_key="test-key", transport=no_connection, log=log.append)
        self.assertEqual((live_count, results[0]["bron"], results[0]["meldingen"]), (0, "regels", []))
        self.assertIn("T01", log[0])


if __name__ == "__main__":
    unittest.main()
