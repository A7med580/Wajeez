"""The routing rules, tested without either model on disk."""

import unittest

import router
from router import Result


class Fake:
    def __init__(self, text="نص", confidence=0.9, seconds=1.0, refused=False, error=None, present=True):
        self.text, self.confidence, self.seconds = text, confidence, seconds
        self.refused, self.error, self.present = refused, error, present
        self.calls = 0

    def available(self):
        return self.present

    def transcribe(self, clip):
        self.calls += 1
        return Result("fake", self.text, self.confidence, self.seconds, refused=self.refused, error=self.error)


class Routing(unittest.TestCase):
    def test_confident_primary_answers_alone(self):
        sirocco, jais = Fake(confidence=0.93), Fake(confidence=0.99)
        d = router.transcribe("clip.wav", sirocco, jais)
        self.assertEqual(d.model, "sirocco")
        self.assertFalse(d.fallback)
        self.assertEqual(jais.calls, 0, "the fallback must not run when the primary is confident")

    def test_low_confidence_falls_back(self):
        sirocco, jais = Fake(confidence=0.55, text="مش دقيق"), Fake(confidence=0.91, text="more accurate")
        d = router.transcribe("clip.wav", sirocco, jais)
        self.assertEqual(d.model, "jais")
        self.assertTrue(d.fallback)
        self.assertIn("under the", d.why)

    def test_low_confidence_keeps_primary_when_fallback_loses(self):
        sirocco, jais = Fake(confidence=0.79, text="أ"), Fake(confidence=0.60, text="ب")
        d = router.transcribe("clip.wav", sirocco, jais)
        self.assertEqual(d.model, "sirocco")
        self.assertIn("did not beat it", d.why)

    def test_fallback_without_confidence_beats_weak_primary(self):
        sirocco, jais = Fake(confidence=0.55), Fake(confidence=None, text="clean")
        d = router.transcribe("clip.wav", sirocco, jais)
        self.assertEqual(d.model, "jais")

    def test_fallback_without_confidence_does_not_beat_strong_primary(self):
        sirocco, jais = Fake(confidence=0.95), Fake(confidence=None, text="clean")
        d = router.transcribe("clip.wav", sirocco, jais)
        self.assertEqual(d.model, "sirocco")
        self.assertEqual(jais.calls, 0)

    def test_missing_fallback_never_blocks_the_answer(self):
        sirocco, jais = Fake(confidence=0.42), Fake(present=False)
        d = router.transcribe("clip.wav", sirocco, jais)
        self.assertEqual(d.model, "sirocco")
        self.assertIn("not available", d.why)
        self.assertEqual(d.tried[-1]["skipped"], "not available")

    def test_missing_primary_uses_fallback(self):
        sirocco, jais = Fake(present=False), Fake(confidence=0.8, text="جيس")
        d = router.transcribe("clip.wav", sirocco, jais)
        self.assertEqual(d.model, "jais")
        self.assertTrue(d.fallback)

    def test_refusal_is_not_an_answer(self):
        sirocco = Fake(text="", refused=True, confidence=0.0)
        jais = Fake(text="جيس", confidence=0.7)
        d = router.transcribe("clip.wav", sirocco, jais)
        self.assertEqual(d.model, "jais")

    def test_both_missing(self):
        d = router.transcribe("clip.wav", Fake(present=False), Fake(present=False))
        self.assertEqual(d.text, "")
        self.assertEqual(d.model, "sirocco")

    def test_compare_mode_runs_both_and_picks_the_better(self):
        sirocco, jais = Fake(confidence=0.81), Fake(confidence=0.95)
        d = router.transcribe("clip.wav", sirocco, jais, mode="compare")
        self.assertEqual(d.model, "jais")
        self.assertEqual((sirocco.calls, jais.calls), (1, 1))
        self.assertIn("compare", d.why)

    def test_forced_modes(self):
        sirocco, jais = Fake(confidence=0.99), Fake(confidence=0.5)
        self.assertEqual(router.transcribe("c", sirocco, jais, mode="jais").model, "jais")
        self.assertEqual(sirocco.calls, 0)

    def test_decision_is_json_ready(self):
        d = router.transcribe("clip.wav", Fake(confidence=0.93), Fake())
        payload = d.as_dict()
        self.assertEqual(payload["model"], "sirocco")
        self.assertIn("why", payload)
        self.assertIsInstance(payload["tried"], list)


if __name__ == "__main__":
    unittest.main()
