from __future__ import annotations

import unittest

from leftover_cleanup.matchers.text_matcher import match_text, merge_signals
from leftover_cleanup.models.app_identity import AppIdentity


class TextMatcherTests(unittest.TestCase):
    def test_match_text_detects_exact_app_name(self) -> None:
        identity = AppIdentity(app_name="Acme Cleaner")
        signals = match_text("Acme Cleaner", identity, "name")

        self.assertTrue(signals.exact_app_name)
        self.assertTrue(signals.partial_app_name)

    def test_match_text_detects_publisher_and_executable(self) -> None:
        identity = AppIdentity(
            app_name="Acme Cleaner",
            publisher="Acme Corp",
            exe_name="acmecleaner.exe",
        )
        signals = merge_signals(
            match_text("Acme Corp", identity, "publisher"),
            match_text("acmecleaner", identity, "exe"),
        )

        self.assertTrue(signals.publisher_match)
        self.assertTrue(signals.exe_match)


if __name__ == "__main__":
    unittest.main()
