"""Tests for the rule-based analysis and the draft replies. No API key or network needed."""
import unittest

from pipeline import config, drafts, rules, storage
from pipeline.__main__ import analyse_with_rules


def msg(text, subject="", sender="Onbekend nummer", channel="whatsapp"):
    return {"id": 1, "kanaal": channel, "ontvangen": "2026-11-16T09:00", "afzender": sender,
            "contact": "", "onderwerp": subject, "tekst": text}


class ClassifyTests(unittest.TestCase):
    def category(self, text, subject=""):
        return rules.classify(msg(text, subject))[0]

    def test_each_category_is_recognised(self):
        cases = {
            "storing": "De ketel geeft een foutcode en we hebben geen warm water.",
            "afspraak": "Ik wil graag mijn afspraak verzetten naar volgende week.",
            "offerte": "Kunnen jullie een offerte maken voor een airco?",
            "factuur": "Ik heb een betalingsherinnering gekregen voor een factuur.",
            "klacht": "Dit is al de derde keer, ik ben zeer ontevreden.",
            "contract": "Ik wil mijn onderhoudscontract opzeggen.",
            "vraag": "Is er subsidie voor isolatie?",
            "overig": "Complimenten voor de monteur!",
        }
        for expected, text in cases.items():
            with self.subTest(expected=expected):
                self.assertEqual(self.category(text), expected)

    def test_subject_counts_too(self):
        self.assertEqual(self.category("Zie bijlage.", subject="Klacht over bezoek"), "klacht")

    def test_complaint_beats_invoice_on_equal_score(self):
        self.assertEqual(self.category("Deze factuur is belachelijk."), "klacht")

    def test_no_keywords_falls_back_on_question_mark(self):
        self.assertEqual(self.category("Kunnen jullie mij even bellen?"), "vraag")
        self.assertEqual(self.category("Tot ziens."), "overig")

    def test_second_topic_is_reported(self):
        _, _, second, _ = rules.classify(msg("De factuur klopt niet en ik wil het onderhoudscontract opzeggen."))
        self.assertIn(second, ("factuur", "contract"))

    def test_uncertain_when_no_keywords_or_close_call(self):
        self.assertTrue(rules.classify(msg("Kunnen jullie mij even bellen?"))[3])
        self.assertTrue(rules.classify(msg("Deze factuur is belachelijk."))[3])
        self.assertFalse(rules.classify(msg("De ketel geeft een foutcode en we hebben geen warm water."))[3])


class UrgencyTests(unittest.TestCase):
    def level(self, text, category):
        return rules.urgency(msg(text), category)[0]

    def test_gas_smell_is_always_high(self):
        self.assertEqual(self.level("Ik ruik een gaslucht, maar het heeft geen haast.", "storing"), "hoog")

    def test_no_heating_is_high(self):
        self.assertEqual(self.level("We hebben geen verwarming.", "storing"), "hoog")

    def test_low_boiler_pressure_is_high(self):
        self.assertEqual(self.level("De druk staat op 0,4 bar.", "storing"), "hoog")
        self.assertEqual(self.level("De druk staat op 1,8 bar.", "storing"), "normaal")

    def test_no_rush_lowers_urgency(self):
        self.assertEqual(self.level("Er is een lekkage, maar geen haast.", "storing"), "normaal")
        self.assertEqual(self.level("Graag een afspraak, geen haast.", "afspraak"), "laag")

    def test_other_is_always_low(self):
        self.assertEqual(self.level("Reageer vandaag nog! Spoed!", "overig"), "laag")

    def test_defaults(self):
        self.assertEqual(self.level("Graag een offerte.", "offerte"), "normaal")
        self.assertEqual(self.level("Wat zijn de tarieven?", "contract"), "laag")
        self.assertEqual(self.level("Ik wil opzeggen.", "contract"), "normaal")


class ExtractionTests(unittest.TestCase):
    def test_order_and_invoice_numbers(self):
        self.assertEqual(rules.extract_order_number(msg("Opdracht zk-41872 graag.")), "ZK-41872")
        self.assertEqual(rules.extract_order_number(msg("Factuur F2026-1187 klopt niet.")), "F2026-1187")
        self.assertIsNone(rules.extract_order_number(msg("Geen nummer bij de hand.")))

    def test_dates(self):
        self.assertEqual(rules.extract_date(msg("Kan het donderdag 19 november?")), "19 november")
        self.assertEqual(rules.extract_date(msg("Op 12-11 gebeld.")), "12-11")
        self.assertEqual(rules.extract_date(msg("Vorige week dinsdag was hij hier.")), "vorige week dinsdag")
        self.assertEqual(rules.extract_date(msg("Geplaatst in mei.")), "mei")
        self.assertIsNone(rules.extract_date(msg("De druk is 0,4 en opdracht ZK-41872.")))

    def test_goedemorgen_is_not_the_date_morgen(self):
        self.assertIsNone(rules.extract_date(msg("Goedemorgen, de ketel lekt.")))
        self.assertEqual(rules.extract_date(msg("Goedemorgen, kan het morgen?")), "morgen")

    def test_name_from_full_sender(self):
        self.assertEqual(rules.extract_name(msg("Hallo.", sender="Ria van den Heuvel")), "Ria van den Heuvel")

    def test_name_from_text(self):
        self.assertEqual(rules.extract_name(msg("Goeiemorgen, Henk Verbeek hier. De ketel lekt.", sender="Henk")),
                         "Henk Verbeek")
        self.assertEqual(rules.extract_name(msg("Hoe laat komt de monteur? Mvg Bram de Groot")), "Bram de Groot")
        self.assertEqual(rules.extract_name(msg("Staat mijn afspraak nog? Naomi Peeters, ZK-42077", sender="Naomi")),
                         "Naomi Peeters")

    def test_no_name_found(self):
        self.assertIsNone(rules.extract_name(msg("wat kost een nieuwe ketel?")))
        self.assertIsNone(rules.extract_name(msg("Gratis scan!\n\nTeam Online Topscore", sender="Team Online Topscore")))


class DraftTests(unittest.TestCase):
    def test_greeting_never_guesses_gender(self):
        self.assertEqual(drafts.greeting("Ria van den Heuvel", "email"), "Beste Ria van den Heuvel,")
        self.assertEqual(drafts.greeting("Henk Verbeek", "whatsapp"), "Hallo Henk,")
        self.assertEqual(drafts.greeting(None, "formulier"), "Beste klant,")
        self.assertEqual(drafts.greeting("Mevr. Koster", "whatsapp"), "Dag mevrouw Koster,")

    def test_formal_for_email_informal_for_whatsapp(self):
        email = analyse_with_rules(msg("We hebben geen verwarming.", sender="Jan Smit", channel="email"))
        whatsapp = analyse_with_rules(msg("We hebben geen verwarming.", sender="Jan Smit", channel="whatsapp"))
        self.assertIn("belt u vandaag", email["concept"])
        self.assertIn("belt je vandaag", whatsapp["concept"])
        self.assertTrue(email["concept"].endswith(config.SIGNATURE_FORMAL))
        self.assertTrue(whatsapp["concept"].endswith(config.SIGNATURE_WHATSAPP))

    def test_gas_smell_gets_safety_advice(self):
        result = analyse_with_rules(msg("Ik ruik een gaslucht bij de ketel."))
        self.assertEqual(result["urgentie"], "hoog")
        self.assertIn("0800-9009", result["concept"])
        self.assertTrue(result["actie"].startswith("VEILIGHEID"))

    def test_spam_gets_no_reply(self):
        result = analyse_with_rules(msg("Beste ondernemer, gratis scan voor een toppositie!", channel="email"))
        self.assertEqual(result["categorie"], "overig")
        self.assertEqual(result["concept"], "")

    def test_order_number_is_used_in_action(self):
        result = analyse_with_rules(msg("Factuur F2026-1187 klopt niet.", sender="Peter Jansen", channel="email"))
        self.assertIn("factuur F2026-1187", result["actie"])

    def test_reply_does_not_repeat_what_the_customer_already_did(self):
        closed = analyse_with_rules(msg("Er is een lekkage in de kelder. Hoofdkraan is dicht.", channel="email"))
        self.assertIn("Goed dat de kraan al dicht is", closed["concept"])
        self.assertNotIn("Draai als dat kan", closed["concept"])
        plain = analyse_with_rules(msg("Er is een lekkage in de kelder.", channel="email"))
        self.assertIn("Draai als dat kan de kraan dicht", plain["concept"])

    def test_unreachable_by_phone_gets_apology_and_call_back_action(self):
        result = analyse_with_rules(msg("De ketel lekt. Ik krijg steeds de voicemail.", channel="email"))
        self.assertIn("Excuses dat we telefonisch niet bereikbaar waren", result["concept"])
        self.assertTrue(result["actie"].startswith("Klant kon ons telefonisch niet bereiken: nu terugbellen."))

    def test_anonymous_price_question_asks_for_details(self):
        result = analyse_with_rules(msg("wat kost een nieuwe ketel?"))
        self.assertEqual(result["categorie"], "offerte")
        self.assertIn("naam", result["concept"])


class DatasetTests(unittest.TestCase):
    """Checks on the 40 demo messages in data/berichten.csv."""

    @classmethod
    def setUpClass(cls):
        cls.messages = storage.read_messages(config.DEFAULT_INPUT)
        cls.results = [analyse_with_rules(message) for message in cls.messages]

    def test_there_are_40_messages(self):
        self.assertEqual(len(self.messages), 40)

    def test_every_result_is_complete_and_valid(self):
        for message, result in zip(self.messages, self.results):
            with self.subTest(id=message["id"]):
                self.assertIn(result["categorie"], config.CATEGORIES)
                self.assertIn(result["urgentie"], config.URGENCIES)
                self.assertEqual(set(result["gegevens"]), {"naam", "ordernummer", "datum"})
                self.assertTrue(result["actie"])
                self.assertTrue(result["reden"])

    def test_no_placeholders_left_in_texts(self):
        for message, result in zip(self.messages, self.results):
            with self.subTest(id=message["id"]):
                self.assertNotIn("{", result["concept"] + result["actie"])

    def test_every_category_occurs(self):
        self.assertEqual({result["categorie"] for result in self.results}, set(config.CATEGORIES))


if __name__ == "__main__":
    unittest.main()
