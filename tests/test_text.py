import unittest

from wajeez import text as T


class TextTests(unittest.TestCase):
    def test_detect_language(self):
        self.assertEqual(T.detect_language("write a python script"), "en")
        self.assertEqual(T.detect_language("اعمل سكربت بايثون"), "ar")
        self.assertEqual(T.detect_language("اعمل python script"), "mixed")
        self.assertEqual(T.detect_language("123 456"), "unknown")

    def test_detect_dialect(self):
        self.assertEqual(T.detect_dialect("انا عايز اعمل حاجة كده دلوقتي"), "egyptian")
        self.assertEqual(T.detect_dialect("يجب أن يتم تنفيذ ذلك حيث أنه ضروري"), "msa")
        self.assertEqual(T.detect_dialect("اعمل سكربت"), "unknown")

    def test_split_sentences_keeps_arabic_question_mark(self):
        parts = T.split_sentences("اعمل ايه؟ انا عايز سكربت. وشكرا")
        self.assertEqual(len(parts), 3)

    def test_split_clauses(self):
        parts = T.split_clauses("اعمل سكربت، وشيل التكرار عشان مش عايز تعقيد")
        self.assertGreaterEqual(len(parts), 2)

    def test_normalize_strips_tashkeel(self):
        self.assertEqual(T.strip_tashkeel("سَكْرِبْت"), "سكربت")
        self.assertEqual(T.normalize("  سَكْرِبْت   بايثون  "), "سكربت بايثون")

    def test_normalize_collapses_repeated_punctuation(self):
        self.assertEqual(T.normalize("why???"), "why?")

    def test_words(self):
        self.assertEqual(len(T.words("one two three")), 3)


if __name__ == "__main__":
    unittest.main()
