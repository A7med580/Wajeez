import json
import unittest

from wajeez import config, routing
from tests.base import TempHomeCase


class RoutingTests(TempHomeCase):
    def setUp(self):
        super().setUp()
        self.table = routing.load_table()

    def test_table_is_dated(self):
        self.assertTrue(self.table["table_version"])
        self.assertTrue(self.table["checked_on"])

    def test_has_the_six_required_categories(self):
        for category in ("coding", "long_document", "quick_chat", "vision", "arabic_heavy", "cheap_bulk"):
            self.assertIn(category, self.table["categories"])

    def test_every_pick_has_a_reason(self):
        for name, entry in self.table["categories"].items():
            self.assertTrue(entry["pick"]["model"], name)
            self.assertTrue(entry["pick"]["provider"], name)
            self.assertGreater(len(entry["pick"]["why"]), 20, name)

    def test_sources_are_listed(self):
        self.assertTrue(self.table["sources"])
        for source in self.table["sources"]:
            self.assertTrue(source["url"].startswith("http"))

    def test_coding_request(self):
        self.assertEqual(routing.recommend(task_type="coding").category, "coding")

    def test_arabic_writing_is_arabic_heavy(self):
        self.assertEqual(routing.recommend(task_type="writing", language="ar").category, "arabic_heavy")

    def test_vision_wins(self):
        self.assertEqual(routing.recommend(task_type="coding", has_image=True).category, "vision")

    def test_long_document_wins_over_coding(self):
        self.assertEqual(routing.recommend(task_type="coding", long_document=True).category, "long_document")

    def test_bulk_wins(self):
        self.assertEqual(routing.recommend(bulk=True).category, "cheap_bulk")

    def test_plain_english_chat(self):
        self.assertEqual(routing.recommend(task_type="other", language="en").category, "quick_chat")

    def test_explicit_category_overrides(self):
        self.assertEqual(routing.recommend(task_type="coding", category="cheap_bulk").category, "cheap_bulk")

    def test_unknown_category_is_an_error(self):
        with self.assertRaises(KeyError):
            routing.recommend(category="nope")

    def test_local_override_wins(self):
        local = {"categories": {"coding": {"pick": {"model": "my-model", "provider": "mine", "why": "because i said so"}}}}
        config.write_json(config.models_override_path(), local)
        table = routing.load_table()
        self.assertEqual(table["categories"]["coding"]["pick"]["model"], "my-model")
        self.assertEqual(table["categories"]["coding"]["pick"]["provider"], "mine")
        # untouched fields survive the merge
        self.assertIn("when", table["categories"]["coding"])

    def test_recommendation_serialises(self):
        payload = routing.recommend(task_type="coding").as_dict()
        self.assertIn("model", payload)
        self.assertIn("why", payload)
        json.dumps(payload)


if __name__ == "__main__":
    unittest.main()
