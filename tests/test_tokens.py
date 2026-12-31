import unittest

from wajeez.tokens import CHARS_PER_TOKEN, count_tokens, estimate_tokens


class TokenTests(unittest.TestCase):
    def test_empty_is_zero(self):
        self.assertEqual(estimate_tokens(""), 0)
        self.assertEqual(count_tokens("").tokens, 0)

    def test_grows_with_length(self):
        short = estimate_tokens("write a test")
        longer = estimate_tokens("write a test for the parser and run it")
        self.assertLess(short, longer)

    def test_arabic_is_denser_than_english(self):
        # Same meaning, roughly the same character count, Arabic costs more.
        english = "clean the data and remove duplicates"
        arabic = "نضف البيانات وشيل التكرار"
        self.assertGreater(estimate_tokens(arabic) / max(len(arabic), 1),
                           estimate_tokens(english) / max(len(english), 1))
        self.assertLess(CHARS_PER_TOKEN["arabic"], CHARS_PER_TOKEN["latin"])

    def test_method_is_labelled_approximate(self):
        count = count_tokens("hello world")
        self.assertTrue(count.approximate)
        self.assertIn("approx", count.method)

    def test_exact_falls_back_honestly(self):
        count = count_tokens("hello world", exact=True)
        if count.approximate:
            self.assertIn("tiktoken not installed", count.method)
        else:
            self.assertIn("exact", count.method.lower())

    def test_deterministic(self):
        text = "اعمل سكربت بايثون يقرأ شيت اكسل"
        self.assertEqual(estimate_tokens(text), estimate_tokens(text))


if __name__ == "__main__":
    unittest.main()
