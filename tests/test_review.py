import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from review import PANEL, checklist, offline_review, readiness, to_markdown  # noqa: E402

SAMPLE = (ROOT / "sample_prd.md").read_text(encoding="utf-8")


class ReviewTests(unittest.TestCase):
    def test_sample_prd_is_missing_metrics_and_risks(self):
        found = checklist(SAMPLE)
        self.assertTrue(found["Problem"])
        self.assertFalse(found["Success metrics"])
        self.assertFalse(found["Risks"])

    def test_offline_review_covers_every_reviewer(self):
        result = offline_review(SAMPLE)
        self.assertEqual([p["reviewer"] for p in result["panel"]], list(PANEL))
        self.assertTrue(all(1 <= p["score"] <= 5 for p in result["panel"]))
        self.assertEqual(len(result["actions"]), 3)

    def test_complete_prd_scores_higher(self):
        full = SAMPLE + ("\nSuccess metrics: skip rate -10% vs baseline.\nNon-goals: podcasts.\n"
                         "Risks: inaccurate explanations, mitigated by templates.\nRollout: 5% A/B test.")
        self.assertGreater(readiness(offline_review(full)), readiness(offline_review(SAMPLE)))
        self.assertEqual(readiness(offline_review(full)), 100)

    def test_markdown_export(self):
        md = to_markdown(offline_review(SAMPLE), checklist(SAMPLE))
        self.assertIn("# PRD review:", md)
        self.assertIn("- [ ] Risks", md)

    def test_app_runs_offline(self):
        from streamlit.testing.v1 import AppTest

        for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
            os.environ.pop(name, None)
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30)
        at.run()
        at.button[0].click().run()
        self.assertFalse(at.exception)
        self.assertIn("panel", at.session_state.result)  # review rendered (metric cards are shadcn components)
        self.assertTrue(any("Reviewer feedback" in h.proto.body for h in at.get("html")))


if __name__ == "__main__":
    unittest.main()
