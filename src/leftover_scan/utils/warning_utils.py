from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field


def is_access_denied_error(exc: OSError) -> bool:
    return isinstance(exc, PermissionError) or getattr(exc, "winerror", None) == 5


def is_not_found_error(exc: OSError) -> bool:
    return isinstance(exc, FileNotFoundError) or getattr(exc, "winerror", None) == 2


@dataclass(frozen=True, slots=True)
class WarningReport:
    summary: tuple[str, ...] = ()
    detailed: tuple[str, ...] = ()


@dataclass(slots=True)
class ScanWarningCollector:
    summary_messages: list[str] = field(default_factory=list)
    detailed_messages: list[str] = field(default_factory=list)
    protected_counts: Counter[str] = field(default_factory=Counter)
    missing_counts: Counter[str] = field(default_factory=Counter)

    def add_scan_exception(self, category: str, target: str, exc: OSError) -> None:
        detail_message = f"Could not scan {category} {target}: {exc}"
        self.detailed_messages.append(detail_message)
        if is_access_denied_error(exc):
            self.protected_counts[category] += 1
            return
        if is_not_found_error(exc):
            self.missing_counts[category] += 1
            return
        self.summary_messages.append(detail_message)

    def add_message(self, message: str) -> None:
        self.summary_messages.append(message)
        self.detailed_messages.append(message)

    def finalize(self) -> WarningReport:
        summary = list(self.summary_messages)
        for category, count in sorted(self.protected_counts.items()):
            summary.append(f"Skipped {count} protected {category} due to access restrictions.")
        for category, count in sorted(self.missing_counts.items()):
            summary.append(f"Skipped {count} missing {category} that were unavailable during scan.")
        return WarningReport(
            summary=tuple(summary),
            detailed=tuple(self.detailed_messages),
        )
