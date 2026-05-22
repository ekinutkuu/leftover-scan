from __future__ import annotations

import unittest

from leftover_cleanup.utils.warning_utils import ScanWarningCollector


class WarningUtilsTests(unittest.TestCase):
    def test_collector_summarizes_permission_denied(self) -> None:
        collector = ScanWarningCollector()

        collector.add_scan_exception("filesystem locations", r"C:\Protected", PermissionError(13, "Access is denied"))

        self.assertEqual(
            ("Skipped 1 protected filesystem locations due to access restrictions.",),
            collector.finalize().summary,
        )
        self.assertEqual(
            ("Could not scan filesystem locations C:\\Protected: [Errno 13] Access is denied",),
            collector.finalize().detailed,
        )

    def test_collector_summarizes_missing_targets(self) -> None:
        collector = ScanWarningCollector()

        collector.add_scan_exception("registry keys", r"HKCR\Missing", FileNotFoundError(2, "Not found"))

        self.assertEqual(
            ("Skipped 1 missing registry keys that were unavailable during scan.",),
            collector.finalize().summary,
        )

    def test_collector_keeps_manual_messages_in_summary_and_details(self) -> None:
        collector = ScanWarningCollector()

        collector.add_message("Registry scan skipped because registry access is unavailable.")
        report = collector.finalize()

        self.assertEqual(
            ("Registry scan skipped because registry access is unavailable.",),
            report.summary,
        )
        self.assertEqual(
            ("Registry scan skipped because registry access is unavailable.",),
            report.detailed,
        )


if __name__ == "__main__":
    unittest.main()
