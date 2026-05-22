from __future__ import annotations

from ..config import get_service_registry_scope
from ..matchers.registry_matcher import match_registry_entry
from ..models.finding import Finding, FindingKind
from ..models.scan_request import ScanRequest
from ..scoring.confidence import score_match
from ..utils.registry_utils import coerce_value_text, iter_subkeys, open_key, read_value, registry_available
from ..utils.warning_utils import ScanWarningCollector, WarningReport


class ServiceScanner:
    def scan(self, request: ScanRequest, excluded_roots: list[str]) -> tuple[list[Finding], WarningReport]:
        del excluded_roots
        findings: list[Finding] = []
        collector = ScanWarningCollector()
        if not registry_available():
            collector.add_message("Service scan skipped because registry access is unavailable.")
            return findings, collector.finalize()

        scope = get_service_registry_scope()
        try:
            with open_key(scope.hive_name, scope.subkey) as services_key:
                for service_name in iter_subkeys(services_key):
                    service_subkey = f"{scope.subkey}\\{service_name}"
                    try:
                        with open_key(scope.hive_name, service_subkey) as service_key:
                            display_name = coerce_value_text(read_value(service_key, "DisplayName"))
                            image_path = coerce_value_text(read_value(service_key, "ImagePath"))
                            description = coerce_value_text(read_value(service_key, "Description"))
                    except OSError as exc:
                        collector.add_scan_exception("services", f"{scope.hive_name}\\{service_subkey}", exc)
                        continue
                    signals = match_registry_entry(
                        f"{scope.hive_name}\\{service_subkey}",
                        display_name,
                        " | ".join(value for value in (image_path, description) if value),
                        request.identity,
                    )
                    scored = score_match(signals, kind=FindingKind.SERVICE, shared_area=True)
                    if scored.actionable:
                        details = {}
                        if image_path:
                            details["image_path"] = image_path
                        findings.append(
                            Finding(
                                kind=FindingKind.SERVICE,
                                location=f"{scope.hive_name}\\{service_subkey}",
                                scope=scope.label,
                                confidence=scored.confidence,
                                reasons=scored.reasons,
                                details=details,
                            )
                        )
        except OSError as exc:
            collector.add_scan_exception("services", f"{scope.hive_name}\\{scope.subkey}", exc)
        return findings, collector.finalize()
