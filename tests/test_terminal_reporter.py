from __future__ import annotations

import unittest

from leftover_cleanup.models.app_identity import AppIdentity
from leftover_cleanup.models.finding import ConfidenceLevel, Finding, FindingKind
from leftover_cleanup.models.scan_result import ScanResult
from leftover_cleanup.reporting.terminal_reporter import ANSI_AMBER, ANSI_RESET, TerminalReporter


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

    def test_render_colors_only_finding_location_when_enabled(self) -> None:
        result = ScanResult(
            identity=AppIdentity(app_name="Example App"),
            findings=[
                Finding(
                    kind=FindingKind.FILESYSTEM,
                    location=r"C:\ProgramData\Example App",
                    scope="program_data",
                    confidence=ConfidenceLevel.MEDIUM,
                    reasons=("exact app name match",),
                )
            ],
        )

        rendered = TerminalReporter().render(result, use_color=True)

        self.assertIn(f"{ANSI_AMBER}C:\\ProgramData\\Example App{ANSI_RESET}", rendered)
        self.assertIn("  - [filesystem] ", rendered)
        self.assertNotIn(f"{ANSI_AMBER}scope:", rendered)

    def test_render_does_not_color_findings_when_disabled(self) -> None:
        result = ScanResult(
            identity=AppIdentity(app_name="Example App"),
            findings=[
                Finding(
                    kind=FindingKind.FILESYSTEM,
                    location=r"C:\ProgramData\Example App",
                    scope="program_data",
                    confidence=ConfidenceLevel.MEDIUM,
                    reasons=("exact app name match",),
                )
            ],
        )

        rendered = TerminalReporter().render(result, use_color=False)

        self.assertIn(r"C:\ProgramData\Example App", rendered)
        self.assertNotIn(ANSI_AMBER, rendered)


if __name__ == "__main__":
    unittest.main()
