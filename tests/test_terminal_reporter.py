from __future__ import annotations

import unittest

from leftover_cleanup.models.app_identity import AppIdentity
from leftover_cleanup.models.scan_result import ScanResult
from leftover_cleanup.reporting.terminal_reporter import TerminalReporter


class TerminalReporterTests(unittest.TestCase):
    def test_render_omits_verbose_details_by_default(self) -> None:
        result = ScanResult(
            identity=AppIdentity(app_name="Example App"),
            warnings=["Skipped 2 protected filesystem locations due to access restrictions."],
            verbose_warnings=["Could not scan filesystem locations C:\\Protected: [Errno 13] Access is denied"],
        )

        rendered = TerminalReporter().render(result)

        self.assertIn("Warnings:", rendered)
        self.assertNotIn("Verbose warning details:", rendered)

    def test_render_includes_verbose_details_when_requested(self) -> None:
        result = ScanResult(
            identity=AppIdentity(app_name="Example App"),
            warnings=["Skipped 2 protected filesystem locations due to access restrictions."],
            verbose_warnings=["Could not scan filesystem locations C:\\Protected: [Errno 13] Access is denied"],
        )

        rendered = TerminalReporter().render(result, verbose_warnings=True)

        self.assertIn("Verbose warning details:", rendered)
        self.assertIn("Could not scan filesystem locations C:\\Protected", rendered)


if __name__ == "__main__":
    unittest.main()
