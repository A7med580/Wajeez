import unittest

from wajeez.analyze import analyze
from wajeez.compress import compress


def run(text):
    return analyze(text, compress(text).text)


class AnalyzeTests(unittest.TestCase):
    def test_detects_coding_task(self):
        self.assertEqual(run("اكتب سكربت بايثون يقرا شيت اكسل").task_type, "coding")
        self.assertEqual(run("write a python script to clean a csv").task_type, "coding")

    def test_detects_writing_task(self):
        self.assertEqual(run("اكتب لي بوست على لينكد ان عن المكتبة").task_type, "writing")

    def test_extracts_word_limit(self):
        result = run("اكتب بوست حوالي 150 كلمة")
        self.assertTrue(any("150" in item for item in result.constraints), result.constraints)

    def test_extracts_page_limit_written_after_the_number(self):
        result = run("اعمل تقرير صفحة واحدة كفاية")
        self.assertTrue(any("1" in item for item in result.constraints), result.constraints)

    def test_extracts_output_language(self):
        self.assertEqual(run("اكتب البوست بالانجليزي").lang_out, "en")
        self.assertEqual(run("write it in arabic").lang_out, "ar")

    def test_extracts_prohibitions(self):
        result = run("بلاش تستخدم مكتبات كتير ولو سمحت متكتبش شرح زيادة")
        joined = " ".join(result.prohibitions)
        self.assertIn("مكتبات", joined)
        self.assertIn("شرح", joined)

    def test_two_prohibitions_in_one_clause_stay_separate(self):
        result = run("بلاش تستخدم مكتبات كتير ولو سمحت متكتبش شرح زيادة")
        self.assertEqual(len(result.prohibitions), 2, result.prohibitions)
        self.assertIn("مكتبات", result.prohibitions[0])
        self.assertIn("شرح", result.prohibitions[1])

    def test_prohibition_fix_turns_phrase_into_noun(self):
        result = run("مش عايز اعقد الدنيا")
        self.assertIn("تعقيد", result.prohibitions)

    def test_extracts_output_format(self):
        result = run("رجع النتيجة json وكمان جدول")
        self.assertIn("json", result.output_format)
        self.assertIn("table", result.output_format)

    def test_code_only_format(self):
        self.assertIn("code_only", run("انا عايز الكود بس").output_format)

    def test_tone_word_inside_another_word_is_not_a_match(self):
        # "ودي" must not be found inside "موديل"
        result = run("انهي موديل احسن استخدمه")
        self.assertFalse(any("ودي" in item for item in result.constraints), result.constraints)

    def test_entities(self):
        result = run("خد الملف من https://example.com/data.csv وابعت على a@b.com")
        self.assertTrue(any("http" in item for item in result.entities))
        self.assertTrue(any("@" in item for item in result.entities))

    def test_arabic_dialect(self):
        self.assertEqual(run("انا عايز حاجة كده").dialect, "egyptian")


if __name__ == "__main__":
    unittest.main()
