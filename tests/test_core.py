import socket
import unittest

from wajeez import config, history, library
from wajeez.core import WHY_IT_MATTERS, CompileError, compile_prompt
from wajeez.rewrite import RewriteRequest
from tests.base import TempHomeCase

MESSY_AR = (
    "بص يا معلم انا عندي مشروع صغير كده عبارة عن سكربت بايثون بيقرا شيت اكسيل فيه بيانات العملاء "
    "وانا عايزه ينضف البيانات دي يعني يشيل المسافات الزيادة ويرتب الارقام ويشيل التكرار "
    "وبعدين يطلعلي تقرير بسيط بالعربي بس مش عايزه يطول اوي يعني صفحة واحدة كفاية "
    "وكمان لو فيه ايميل غلط يقولي عليه وبلاش تستخدم مكتبات كتير عشان مش عايز اعقد الدنيا "
    "ولو سمحت متكتبش شرح زيادة انا عايز الكود بس وشكرا"
)

MESSY_EN = (
    "hey so basically i was wondering if you could maybe help me write a python script that reads "
    "an excel file with customer data and cleans it up, like remove extra spaces, fix the numbers, "
    "remove duplicates, and then also give me a short report about it in english, one page max, and "
    "please don't use too many libraries, and honestly just give me the code, thanks so much"
)


class CoreTests(TempHomeCase):
    def test_compiles_arabic_and_saves_tokens(self):
        result = compile_prompt(MESSY_AR, keep_history=False)
        self.assertLess(result.after.tokens, result.before.tokens)
        self.assertGreater(result.saved_percent, 5)
        self.assertIn("Task:", result.prompt)

    def test_compiles_english_and_saves_tokens(self):
        result = compile_prompt(MESSY_EN, keep_history=False)
        self.assertLess(result.after.tokens, result.before.tokens)
        self.assertIn("Task:", result.prompt)

    def test_mixed_is_the_default_shape(self):
        result = compile_prompt(MESSY_AR, keep_history=False)
        self.assertEqual(result.shape, "mixed")
        self.assertIn("Task:", result.prompt)
        self.assertIn("بايثون", result.prompt)

    def test_arabic_shape(self):
        result = compile_prompt(MESSY_AR, shape="ar", keep_history=False)
        self.assertIn("المهمة:", result.prompt)
        self.assertNotIn("Task:", result.prompt)

    def test_recommendation_is_present_with_a_reason(self):
        result = compile_prompt(MESSY_AR, keep_history=False)
        self.assertEqual(result.recommendation.category, "coding")
        self.assertTrue(result.recommendation.model)
        self.assertGreater(len(result.recommendation.why), 20)

    def test_glossary_swaps_are_reported(self):
        result = compile_prompt("عايز ديبلويمنت للايجينتس على السيرفر", keep_history=False)
        self.assertGreaterEqual(len(result.glossary_swaps), 2)
        self.assertIn("deployment", result.prompt)

    def test_glossary_can_be_switched_off(self):
        result = compile_prompt("عايز ديبلويمنت للايجينتس", use_glossary=False, keep_history=False)
        self.assertEqual(result.glossary_swaps, [])
        self.assertIn("ديبلويمنت", result.prompt)

    def test_runs_with_no_network(self):
        original = socket.socket

        def blocked(*args, **kwargs):
            raise AssertionError("the offline engine must not open a socket")

        socket.socket = blocked
        try:
            result = compile_prompt(MESSY_AR, keep_history=False)
        finally:
            socket.socket = original
        self.assertTrue(result.prompt)

    def test_empty_input_is_a_clear_error(self):
        with self.assertRaises(CompileError) as caught:
            compile_prompt("   ")
        self.assertIn("nothing to compile", str(caught.exception))

    def test_unknown_shape_is_an_error(self):
        with self.assertRaises(CompileError):
            compile_prompt("hello", shape="fr")

    def test_history_is_recorded_by_default(self):
        compile_prompt(MESSY_EN)
        entries = history.recent()
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["task_type"], "coding")

    def test_history_can_be_skipped(self):
        compile_prompt(MESSY_EN, keep_history=False)
        self.assertEqual(history.recent(), [])

    def test_save_and_reuse_a_prompt(self):
        result = compile_prompt(MESSY_EN, save_as="cleaner", keep_history=False)
        self.assertIn("cleaner", library.names())
        reused = compile_prompt("نضف الشيت ده", use="cleaner", keep_history=False)
        self.assertIn(result.prompt.splitlines()[0], reused.prompt)

    def test_example_gate_in_the_pipeline(self):
        result = compile_prompt(MESSY_EN, example="a much longer example " * 40, keep_history=False)
        self.assertTrue(any("example dropped" in note for note in result.notes))

    def test_rewriter_seam_is_used_when_shorter(self):
        def fake_rewriter(request):
            self.assertIsInstance(request, RewriteRequest)
            return "Task: clean the sheet. Constraints: no extra libraries."

        result = compile_prompt(MESSY_AR, rewriter=fake_rewriter, keep_history=False)
        self.assertEqual(result.level, "rewritten")
        self.assertIn("clean the sheet", result.prompt)

    def test_rewriter_is_not_used_when_longer(self):
        def bloated(request):
            return "Task: " + "very long wording " * 100

        result = compile_prompt(MESSY_AR, rewriter=bloated, keep_history=False)
        self.assertNotEqual(result.level, "rewritten")

    def test_why_it_matters_is_stated_without_a_number(self):
        self.assertIn("wrong answer", WHY_IT_MATTERS)
        self.assertNotIn("%", WHY_IT_MATTERS)
        self.assertNotIn("$", WHY_IT_MATTERS)

    def test_json_payload_shape(self):
        payload = compile_prompt(MESSY_EN, keep_history=False).as_dict()
        for key in ("prompt", "before", "after", "saved", "saved_percent", "recommended", "notes", "shape"):
            self.assertIn(key, payload)
        self.assertEqual(payload["before"] - payload["after"], payload["saved"])


if __name__ == "__main__":
    unittest.main()
