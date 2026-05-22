from __future__ import annotations

import os
from pathlib import Path

from ..matchers.text_matcher import match_text, merge_signals
from ..models.finding import Finding, FindingKind
from ..models.scan_request import ScanRequest
from ..scoring.confidence import score_match
from ..utils.warning_utils import ScanWarningCollector, WarningReport
from ..utils.windows_env import WindowsEnvironment


class TaskScanner:
    def __init__(self, environment: WindowsEnvironment) -> None:
        self.environment = environment

    def scan(self, request: ScanRequest, excluded_roots: list[str]) -> tuple[list[Finding], WarningReport]:
        del excluded_roots
        findings: list[Finding] = []
        collector = ScanWarningCollector()
        root = self.environment.tasks_root
        if not root.exists():
            return findings, collector.finalize()

        stack: list[tuple[Path, int]] = [(root, 0)]
        while stack:
            current_dir, depth = stack.pop()
            try:
                with os.scandir(current_dir) as entries:
                    for entry in entries:
                        entry_path = Path(entry.path)
                        if entry.is_dir(follow_symlinks=False):
                            if depth + 1 < request.max_filesystem_depth:
                                stack.append((entry_path, depth + 1))
                            continue
                        content = _read_text_preview(entry_path)
                        signals = merge_signals(
                            match_text(entry_path.stem, request.identity, "task_name"),
                            match_text(content, request.identity, "task_content"),
                        )
                        scored = score_match(signals, kind=FindingKind.TASK, shared_area=True)
                        if scored.actionable:
                            findings.append(
                                Finding(
                                    kind=FindingKind.TASK,
                                    location=str(entry_path),
                                    scope="scheduled_tasks",
                                    confidence=scored.confidence,
                                    reasons=scored.reasons,
                                    details={},
                                )
                            )
            except (OSError, PermissionError) as exc:
                collector.add_scan_exception("task directories", str(current_dir), exc)
        return findings, collector.finalize()


def _read_text_preview(path: Path) -> str | None:
    for encoding in ("utf-8", "utf-16", "utf-16-le"):
        try:
            with path.open("r", encoding=encoding, errors="ignore") as handle:
                return handle.read(4096)
        except OSError:
            return None
        except UnicodeError:
            continue
    return None
