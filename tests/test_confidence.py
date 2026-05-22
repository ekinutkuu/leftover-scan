from __future__ import annotations

import unittest

from leftover_cleanup.matchers.text_matcher import match_text, merge_signals
from leftover_cleanup.models.app_identity import AppIdentity
from leftover_cleanup.models.finding import ConfidenceLevel, FindingKind
from leftover_cleanup.scoring.confidence import score_match


class ConfidenceTests(unittest.TestCase):
    def test_score_match_returns_high_confidence_for_multiple_strong_signals(self) -> None:
        identity = AppIdentity(app_name="Acme Cleaner", publisher="Acme Corp", exe_name="acmecleaner.exe")
        signals = merge_signals(
            match_text("Acme Cleaner", identity, "name"),
            match_text("Acme Corp", identity, "publisher"),
            match_text("acmecleaner", identity, "exe"),
        )

        scored = score_match(signals, kind=FindingKind.FILESYSTEM)

        self.assertTrue(scored.actionable)
        self.assertEqual(ConfidenceLevel.HIGH, scored.confidence)

    def test_score_match_respects_shared_area_penalty(self) -> None:
        identity = AppIdentity(app_name="Example Suite")
        signals = match_text("Example Suite", identity, "name")

        scored = score_match(signals, kind=FindingKind.REGISTRY, shared_area=True)

        self.assertTrue(scored.actionable)
        self.assertEqual(ConfidenceLevel.MEDIUM, scored.confidence)


if __name__ == "__main__":
    unittest.main()
