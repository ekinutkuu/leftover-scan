from __future__ import annotations
 
import os
import sys

from ..models.finding import ConfidenceLevel
from ..models.scan_result import ScanResult


ANSI_AMBER = "\033[38;5;214m"
ANSI_RESET = "\033[0m"


class TerminalReporter:
    def render(
        self,
        result: ScanResult,
        *,
        verbose_warnings: bool = False,
        use_color: bool | None = None,
    ) -> str:
        color_enabled = self._should_use_color() if use_color is None else use_color
        lines: list[str] = []
        lines.append(f"Scan target: {result.identity.app_name}")
        if result.identity.publisher:
            lines.append(f"Publisher hint: {result.identity.publisher}")
        if result.identity.exe_name:
            lines.append(f"Executable hint: {result.identity.exe_name}")

        lines.append("")
        lines.append("Discovered install roots:")
        if result.discovered_install_roots:
            for root in result.discovered_install_roots:
                lines.append(f"  - {root}")
        else:
            lines.append("  - none")

        if result.warnings:
            lines.append("")
            lines.append("Warnings:")
            for warning in result.warnings:
                lines.append(f"  - {warning}")

        if verbose_warnings and result.verbose_warnings:
            lines.append("")
            lines.append("Verbose warning details:")
            for warning in result.verbose_warnings:
                lines.append(f"  - {warning}")

        if not result.findings:
            lines.append("")
            lines.append("No leftover candidates found.")
            return "\n".join(lines)

        for confidence in (ConfidenceLevel.HIGH, ConfidenceLevel.MEDIUM, ConfidenceLevel.LOW):
            bucket = [finding for finding in result.findings if finding.confidence == confidence]
            if not bucket:
                continue
            lines.append("")
            lines.append(f"{confidence.value.upper()} confidence findings ({len(bucket)}):")
            for finding in bucket:
                reason_text = ", ".join(finding.reasons) if finding.reasons else "match"
                lines.append(
                    f"  - [{finding.kind.value}] {self._format_finding_location(finding.location, use_color=color_enabled)}"
                )
                lines.append(f"    scope: {finding.scope}")
                lines.append(f"    reasons: {reason_text}")
        return "\n".join(lines)

    @staticmethod
    def _format_finding_location(location: str, *, use_color: bool) -> str:
        if not use_color:
            return location
        return f"{ANSI_AMBER}{location}{ANSI_RESET}"

    @staticmethod
    def _should_use_color() -> bool:
        if os.environ.get("NO_COLOR"):
            return False
        if os.environ.get("FORCE_COLOR"):
            return True
        return sys.stdout.isatty()
