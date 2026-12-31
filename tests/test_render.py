import unittest

from wajeez.analyze import Analysis
from wajeez.render import LEVELS, SHAPES, example_worth_it, render, render_adaptive


def analysis(**kwargs):
    base = dict(language="ar", dialect="egyptian", task_type="coding",
                task="اعمل سكربت ينضف البيانات", constraints=["1 صفحة كحد أقصى"],
                prohibitions=["مكتبات كتير"], output_format=["report"],
                success=["الكود يعمل من غير أخطاء."])
    base.update(kwargs)
    return Analysis(**base)


class RenderTests(unittest.TestCase):
    def test_shapes_are_three(self):
        self.assertEqual(SHAPES, ("mixed", "ar", "en"))

    def test_mixed_uses_english_scaffold_and_keeps_arabic_content(self):
        text = render(analysis(), shape="mixed")
        self.assertIn("Role:", text)
        self.assertIn("Task:", text)
        self.assertIn("اعمل سكربت", text)

    def test_arabic_shape_uses_arabic_labels(self):
        text = render(analysis(), shape="ar")
        self.assertIn("الدور:", text)
        self.assertIn("المهمة:", text)
        self.assertNotIn("Role:", text)

    def test_english_shape_keeps_words(self):
        text = render(analysis(), shape="en")
        self.assertIn("Role:", text)
        self.assertIn("اعمل سكربت", text)

    def test_empty_sections_are_omitted(self):
        text = render(Analysis(language="en", task="do the thing"), shape="en")
        self.assertEqual(text, "Task: do the thing.")
        self.assertNotIn("Constraints", text)

    def test_levels_shrink(self):
        full = render(analysis(), shape="en", level="full")
        lean = render(analysis(), shape="en", level="lean")
        minimal = render(analysis(), shape="en", level="minimal")
        self.assertGreater(len(full), len(lean))
        self.assertGreater(len(lean), len(minimal))

    def test_prohibitions_render_in_the_language_of_the_phrase(self):
        # an Arabic prohibition keeps an Arabic prefix, even in an English scaffold
        self.assertIn("بدون مكتبات كتير", render(analysis(), shape="en"))
        self.assertIn("بدون مكتبات كتير", render(analysis(), shape="ar"))
        english = analysis(language="en", task="clean the sheet", prohibitions=["extra libraries"])
        self.assertIn("avoid extra libraries", render(english, shape="en"))

    def test_adaptive_falls_back_when_nothing_saves(self):
        small = analysis(task="clean it")
        text, level = render_adaptive(small, source_tokens=5)
        self.assertIn("minimal", level)
        self.assertEqual(text, "Task: clean it.")

    def test_adaptive_keeps_full_structure_when_it_pays(self):
        long_source = "انا عايز اعمل حاجة " * 40
        from wajeez.tokens import estimate_tokens
        text, level = render_adaptive(analysis(), estimate_tokens(long_source))
        self.assertEqual(level, "full")

    def test_example_gate_rejects_a_costly_example(self):
        ok, reason = example_worth_it("a very long example " * 30, "short guidance", 50, 40)
        self.assertFalse(ok)
        self.assertIn("tokens", reason)

    def test_example_gate_accepts_a_cheap_example(self):
        ok, _ = example_worth_it("x -> y", "explain the mapping in detail", 200, 20)
        self.assertTrue(ok)

    def test_no_example_is_no_example(self):
        ok, reason = example_worth_it("", "anything", 10, 5)
        self.assertFalse(ok)
        self.assertEqual(reason, "no example")


if __name__ == "__main__":
    unittest.main()
