from __future__ import annotations

import os
from pathlib import Path

from ..config import get_filesystem_scopes
from ..matchers.path_matcher import is_excluded_path, match_path
from ..models.finding import Finding, FindingKind
from ..models.scan_request import ScanRequest
from ..scoring.confidence import score_match
from ..utils.warning_utils import ScanWarningCollector, WarningReport
from ..utils.windows_env import WindowsEnvironment


class FilesystemScanner:
    def __init__(self, environment: WindowsEnvironment) -> None:
        self.environment = environment

    def scan(self, request: ScanRequest, excluded_roots: list[str]) -> tuple[list[Finding], WarningReport]:
        findings: list[Finding] = []
        collector = ScanWarningCollector()
        scopes = get_filesystem_scopes(
            self.environment,
            include_user_data=request.include_user_data,
            include_extended=request.include_extended,
        )
        for scope in scopes:
            if not scope.path.exists():
                continue
            findings.extend(
                self._scan_scope(
                    scope.path,
                    scope_label=scope.label,
                    request=request,
                    excluded_roots=excluded_roots,
                    risky_user_data=scope.risky_user_data,
                    shared_area=scope.shared_area,
                    warning_collector=collector,
                )
            )
        return findings, collector.finalize()

    def _scan_scope(
        self,
        root: Path,
        *,
        scope_label: str,
        request: ScanRequest,
        excluded_roots: list[str],
        risky_user_data: bool,
        shared_area: bool,
        warning_collector: ScanWarningCollector,
    ) -> list[Finding]:
        findings: list[Finding] = []
        stack: list[tuple[Path, int]] = [(root, 0)]
        while stack:
            current_dir, depth = stack.pop()
            try:
                with os.scandir(current_dir) as entries:
                    for entry in entries:
                        entry_path = Path(entry.path)
                        if is_excluded_path(str(entry_path), excluded_roots):
                            continue
                        signals = match_path(str(entry_path), request.identity)
                        scored = score_match(
                            signals,
                            kind=FindingKind.FILESYSTEM,
                            risky_user_data=risky_user_data,
                            shared_area=shared_area,
                        )
                        if scored.actionable:
                            findings.append(
                                Finding(
                                    kind=FindingKind.FILESYSTEM,
                                    location=str(entry_path),
                                    scope=scope_label,
                                    confidence=scored.confidence,
                                    reasons=scored.reasons,
                                    details={"entry_type": "directory" if entry.is_dir(follow_symlinks=False) else "file"},
                                )
                            )
                        if entry.is_dir(follow_symlinks=False) and depth + 1 < request.max_filesystem_depth:
                            stack.append((entry_path, depth + 1))
            except (OSError, PermissionError) as exc:
                warning_collector.add_scan_exception("filesystem locations", str(current_dir), exc)
        return findings
