import json
import os
import unittest

from wajeez import config, glossary
from tests.base import TempHomeCase


class GlossaryTests(TempHomeCase):
    def test_ships_a_real_glossary(self):
        self.assertGreaterEqual(len(glossary.terms()), 200)

    def test_replaces_the_terms_egyptians_actually_use(self):
        text, applied = glossary.apply("عايز اعمل ديبلويمنت للايجينتس والبرومبت")
        self.assertIn("deployment", text)
        self.assertIn("agents", text)
        self.assertIn("prompt", text)
        self.assertGreaterEqual(len(applied), 3)

    def test_handles_the_definite_article(self):
        text, _ = glossary.apply("الديبلويمنت خلص")
        self.assertTrue(text.startswith("deployment"))

    def test_handles_plural_suffix(self):
        text, _ = glossary.apply("عندي باكدجات كتير")
        self.assertIn("packages", text)

    def test_leaves_plain_arabic_alone(self):
        text, applied = glossary.apply("اكتب لي رسالة قصيرة عن الشغل")
        self.assertEqual(applied, [])
        self.assertIn("رسالة", text)

    def test_does_not_replace_inside_a_word(self):
        text, applied = glossary.apply("تابوت خشب")
        self.assertEqual(applied, [])
        self.assertEqual(text, "تابوت خشب")

    def test_article_form_is_still_a_match(self):
        text, applied = glossary.apply("الكودينج مشكلة")
        self.assertIn("coding", text)
        self.assertEqual(len(applied), 1)

    def test_local_addition_persists(self):
        glossary.add("تست كيس", "test case")
        self.assertEqual(glossary.terms()["تست كيس"], "test case")
        text, _ = glossary.apply("اكتب تست كيس")
        self.assertIn("test case", text)

    def test_local_addition_lives_in_the_home_directory(self):
        path = glossary.add("ديبلويمنت", "deployment")
        self.assertEqual(path, config.glossary_path())
        with open(path, encoding="utf-8") as handle:
            payload = json.load(handle)
        self.assertEqual(payload["terms"]["ديبلويمنت"], "deployment")

    def test_local_override_wins(self):
        glossary.add("ايجينت", "AI agent")
        text, _ = glossary.apply("شغل الايجينت")
        self.assertIn("AI agent", text)

    def test_remove(self):
        glossary.add("تست كيس", "test case")
        self.assertTrue(glossary.remove("تست كيس"))
        self.assertNotIn("تست كيس", glossary.terms())

    def test_add_requires_both_sides(self):
        with self.assertRaises(ValueError):
            glossary.add("", "deployment")

    def test_shipped_file_is_editable_data(self):
        with open(glossary.GLOSSARY_PATH, encoding="utf-8") as handle:
            payload = json.load(handle)
        self.assertIn("terms", payload)
        self.assertIn("updated", payload)
        self.assertIsInstance(payload["terms"], dict)


if __name__ == "__main__":
    unittest.main()
