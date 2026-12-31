import unittest

from wajeez.compress import collapse_repeats, compress, drop_repeated_sentences, strip_filler


class CompressTests(unittest.TestCase):
    def test_strips_english_filler(self):
        out, removed = strip_filler("hey so basically please write a python script thanks so much")
        self.assertNotIn("basically", out)
        self.assertNotIn("thanks", out)
        self.assertIn("python script", out)
        self.assertGreater(removed, 2)

    def test_strips_arabic_filler(self):
        out, removed = strip_filler("بص يا معلم لو سمحت عايز اعمل سكربت بايثون وشكرا")
        self.assertNotIn("بص", out)
        self.assertNotIn("لو سمحت", out)
        self.assertNotIn("شكرا", out)
        self.assertIn("سكربت بايثون", out)
        self.assertGreater(removed, 2)

    def test_keeps_meaning_words(self):
        source = "write a python script that reads an excel file and removes duplicates"
        out, _ = strip_filler(source)
        for word in ("python", "excel", "duplicates"):
            self.assertIn(word, out)

    def test_collapses_repeated_words(self):
        out, count = collapse_repeats("the the script script works")
        self.assertEqual(out, "the script works")
        self.assertGreater(count, 0)

    def test_drops_near_duplicate_sentences(self):
        kept, dropped = drop_repeated_sentences([
            "write a python script that cleans the data",
            "write a python script that cleans the data",
        ])
        self.assertEqual(len(kept), 1)
        self.assertEqual(dropped, 1)

    def test_compress_shortens_messy_arabic(self):
        source = ("بص يا معلم انا عايز حاجة كده يعني عبارة عن سكربت صغير، "
                  "انا عايز سكربت صغير بايثون، وشكرا ليك")
        result = compress(source)
        self.assertLess(len(result.text), len(source))
        self.assertGreater(result.removed_total, 0)
        self.assertIn("بايثون", result.text)

    def test_compress_never_returns_empty(self):
        result = compress("شكرا")
        self.assertTrue(result.text.strip())


if __name__ == "__main__":
    unittest.main()
