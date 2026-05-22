from __future__ import annotations

from .discovery.install_root_detector import InstallRootDetector
from .models.finding import ConfidenceLevel, Finding
from .models.scan_request import ScanRequest
from .models.scan_result import ScanResult
from .scanners.filesystem_scanner import FilesystemScanner
from .scanners.registry_scanner import RegistryScanner
from .scanners.service_scanner import ServiceScanner
from .scanners.task_scanner import TaskScanner
from .utils.path_utils import path_key
from .utils.windows_env import WindowsEnvironment, get_windows_environment


class ScanEngine:
    def __init__(self, environment: WindowsEnvironment | None = None) -> None:
        self.environment = environment or get_windows_environment()
        self.install_root_detector = InstallRootDetector(self.environment)
        self.filesystem_scanner = FilesystemScanner(self.environment)
        self.registry_scanner = RegistryScanner()
        self.task_scanner = TaskScanner(self.environment)
        self.service_scanner = ServiceScanner()

    def scan(self, request: ScanRequest) -> ScanResult:
        detection = self.install_root_detector.detect(request.identity)
        findings: list[Finding] = []
        warnings = list(detection.warnings)
        verbose_warnings = list(detection.warnings)
        errors: list[str] = []

        scanner_batches = [
            self.filesystem_scanner.scan(request, detection.roots),
            self.registry_scanner.scan(request, detection.roots),
            self.task_scanner.scan(request, detection.roots),
            self.service_scanner.scan(request, detection.roots),
        ]
        for batch_findings, warning_report in scanner_batches:
            findings.extend(batch_findings)
            warnings.extend(warning_report.summary)
            verbose_warnings.extend(warning_report.detailed)

        deduped = self._dedupe_findings(findings)
        deduped.sort(key=self._finding_sort_key)
        return ScanResult(
            identity=request.identity,
            discovered_install_roots=detection.roots,
            findings=deduped,
            warnings=self._dedupe_strings(warnings),
            verbose_warnings=self._dedupe_strings(verbose_warnings),
            errors=errors,
        )

    @staticmethod
    def _dedupe_findings(findings: list[Finding]) -> list[Finding]:
        by_key: dict[tuple[str, str], Finding] = {}
        for finding in findings:
            key = (finding.kind.value, path_key(finding.location))
            existing = by_key.get(key)
            if existing is None:
                by_key[key] = finding
                continue
            by_key[key] = existing.merged_with(finding)
        return list(by_key.values())

    @staticmethod
    def _finding_sort_key(finding: Finding) -> tuple[int, str, str]:
        confidence_rank = {
            ConfidenceLevel.HIGH: 0,
            ConfidenceLevel.MEDIUM: 1,
            ConfidenceLevel.LOW: 2,
        }
        return (confidence_rank[finding.confidence], finding.kind.value, finding.location.casefold())

    @staticmethod
    def _dedupe_strings(items: list[str]) -> list[str]:
        seen: set[str] = set()
        result: list[str] = []
        for item in items:
            key = item.casefold()
            if key in seen:
                continue
            seen.add(key)
            result.append(item)
        return result
