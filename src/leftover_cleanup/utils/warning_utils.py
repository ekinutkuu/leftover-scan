from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field


def is_access_denied_error(exc: OSError) -> bool:
    return isinstance(exc, PermissionError) or getattr(exc, "winerror", None) == 5


def is_not_found_error(exc: OSError) -> bool:
    return isinstance(exc, FileNotFoundError) or getattr(exc, "winerror", None) == 2


@dataclass(slots=True)
class ScanWarningCollector:
    unexpected_messages: list[str] = field(default_factory=list)
    protected_counts: Counter[str] = field(default_factory=Counter)
    missing_counts: Counter[str] = field(default_factory=Counter)

    def add_scan_exception(self, category: str, target: str, exc: OSError) -> None:
        if is_access_denied_error(exc):
            self.protected_counts[category] += 1
            return
        if is_not_found_error(exc):
            self.missing_counts[category] += 1
            return
        self.unexpected_messages.append(f"Could not scan {category} {target}: {exc}")

    def add_message(self, message: str) -> None:
        self.unexpected_messages.append(message)

    def finalize(self) -> list[str]:
        warnings = list(self.unexpected_messages)
        for category, count in sorted(self.protected_counts.items()):
            warnings.append(f"Skipped {count} protected {category} due to access restrictions.")
        for category, count in sorted(self.missing_counts.items()):
            warnings.append(f"Skipped {count} missing {category} that were unavailable during scan.")
        return warnings
