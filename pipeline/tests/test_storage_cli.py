"""Tests for file handling, the command line and the evaluation. No API key or network needed."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from pipeline import config, evaluate, storage
from pipeline.__main__ import main, process

HEADER = "id;kanaal;ontvangen;afzender;contact;onderwerp;tekst\n"
ROW = '1;email;2026-11-16T09:00;Jan Smit;jan@voorbeeld.example;Storing;"Geen verwarming.\nGraag hulp."\n'


def forbidden_transport(*args, **kwargs):
    raise AssertionError("the network must not be used in this test")


class TempDirTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)

    def write(self, name, content, encoding="utf-8"):
        path = self.tmp / name
        path.write_text(content, encoding=encoding)
        return path


class StorageTests(TempDirTestCase):
    def test_reads_semicolon_csv_with_bom_and_multiline_text(self):
        messages = storage.read_messages(self.write("b.csv", HEADER + ROW, encoding="utf-8-sig"))
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0]["id"], 1)
        self.assertEqual(messages[0]["tekst"], "Geen verwarming.\nGraag hulp.")

    def test_reads_comma_csv(self):
        content = (HEADER + ROW).replace(";", ",")
        self.assertEqual(storage.read_messages(self.write("b.csv", content))[0]["afzender"], "Jan Smit")

    def test_missing_column_gives_clear_error(self):
        with self.assertRaises(ValueError) as context:
            storage.read_messages(self.write("b.csv", "id;kanaal\n1;email\n"))
        self.assertIn("tekst", str(context.exception))

    def test_results_round_trip(self):
        path = self.tmp / "out" / "resultaten.js"
        storage.write_results(path, {"bron": "regels"}, [{"id": 1, "tekst": 'Met "quotes" en € en };'}])
        content = path.read_text(encoding="utf-8")
        self.assertIn("window.KLANTCONTACT_DATA = ", content)
        self.assertEqual(storage.read_results(path)["berichten"][0]["tekst"], 'Met "quotes" en € en };')


class CommandLineTests(TempDirTestCase):
    def run_main(self, *args, env=None, transport=None):
        lines = []
        with mock.patch.dict(os.environ, env or {}, clear=False):
            if env is None:
                os.environ.pop("ANTHROPIC_API_KEY", None)
            code = main(list(args), transport=transport, log=lines.append)
        return code, "\n".join(lines)

    def test_default_run_writes_40_rule_based_results(self):
        output = self.tmp / "resultaten.js"
        code, _ = self.run_main("--output", str(output), transport=forbidden_transport)
        self.assertEqual(code, 0)
        data = storage.read_results(output)
        self.assertEqual(len(data["berichten"]), 40)
        self.assertEqual(data["meta"]["bron"], "regels")
        self.assertTrue(all(result["bron"] == "regels" for result in data["berichten"]))

    def test_live_without_key_falls_back_to_rules_without_network(self):
        output = self.tmp / "resultaten.js"
        code, text = self.run_main("--live", "--output", str(output), transport=forbidden_transport)
        self.assertEqual(code, 0)
        self.assertIn("ANTHROPIC_API_KEY is niet ingesteld", text)
        self.assertEqual(storage.read_results(output)["meta"]["bron"], "regels")

    def test_key_without_live_flag_does_not_call_the_api(self):
        output = self.tmp / "resultaten.js"
        code, _ = self.run_main("--output", str(output), env={"ANTHROPIC_API_KEY": "test-key"},
                                transport=forbidden_transport)
        self.assertEqual(code, 0)
        self.assertEqual(storage.read_results(output)["meta"]["bron"], "regels")

    def test_missing_input_file_returns_error_code(self):
        code, text = self.run_main("--input", str(self.tmp / "bestaat-niet.csv"))
        self.assertEqual(code, 1)
        self.assertIn("Fout", text)

    def test_evaluate_prints_report_and_writes_nothing(self):
        output = self.tmp / "resultaten.js"
        code, text = self.run_main("--evaluate", "--output", str(output))
        self.assertEqual(code, 0)
        self.assertIn("categorie", text)
        self.assertFalse(output.exists())


class ControlSetTests(TempDirTestCase):
    """The control set: messages the rules were never tuned on."""

    def test_control_set_is_complete_and_labelled(self):
        messages = storage.read_messages(config.CONTROL_INPUT)
        labels = storage.read_labels(config.CONTROL_LABELS)
        self.assertEqual(len(messages), 12)
        self.assertEqual({message["id"] for message in messages}, set(labels))
        for label in labels.values():
            self.assertIn(label["categorie"], config.CATEGORIES)
            self.assertIn(label["urgentie"], config.URGENCIES)

    def test_control_ids_do_not_overlap_with_demo_set(self):
        demo_ids = {message["id"] for message in storage.read_messages(config.DEFAULT_INPUT)}
        control_ids = {message["id"] for message in storage.read_messages(config.CONTROL_INPUT)}
        self.assertFalse(demo_ids & control_ids)

    def test_quality_scores_are_written_to_the_results_file(self):
        output = self.tmp / "resultaten.js"
        main(["--output", str(output)], log=lambda line: None)
        scores = storage.read_results(output)["meta"]["kwaliteit"]
        self.assertEqual(scores["demoset"]["totaal"], 40)
        self.assertEqual(scores["controleset"]["totaal"], 12)
        for name in ("demoset", "controleset"):
            for field in ("categorie", "urgentie", "naam", "ordernummer"):
                self.assertTrue(0 <= scores[name][field] <= scores[name]["totaal"])


class EvaluateTests(unittest.TestCase):
    def test_counts_correct_and_wrong(self):
        results = [
            {"id": 1, "categorie": "storing", "urgentie": "hoog", "gegevens": {"naam": "Jan", "ordernummer": None}},
            {"id": 2, "categorie": "vraag", "urgentie": "laag", "gegevens": {"naam": None, "ordernummer": "ZK-1"}},
            {"id": 3, "categorie": "vraag", "urgentie": "laag", "gegevens": {"naam": None, "ordernummer": None}},
        ]
        labels = {1: {"categorie": "storing", "urgentie": "normaal", "naam": "Jan", "ordernummer": None},
                  2: {"categorie": "offerte", "urgentie": "laag", "naam": None, "ordernummer": "ZK-1"}}
        report = evaluate.evaluate(results, labels)
        self.assertEqual(report["total"], 2)  # message 3 has no label
        self.assertEqual(report["fields"]["categorie"]["correct"], 1)
        self.assertEqual(report["fields"]["categorie"]["wrong"], [(2, "offerte", "vraag")])
        self.assertEqual(report["fields"]["urgentie"]["correct"], 1)
        self.assertEqual(report["fields"]["naam"]["correct"], 2)
        self.assertIn("1 van 2 goed (50%)", evaluate.format_report(report, "Test"))


class CommittedResultsTests(unittest.TestCase):
    """The file the page loads must be exactly what the rule-based pipeline produces."""

    def test_results_file_matches_rule_based_output(self):
        data = storage.read_results(config.DEFAULT_OUTPUT)
        if data["meta"].get("bron") != "regels":
            self.skipTest("data/resultaten.js was not made in rule-based mode")
        expected, _ = process(storage.read_messages(config.DEFAULT_INPUT))
        self.assertEqual(data["berichten"], expected)


if __name__ == "__main__":
    unittest.main()
