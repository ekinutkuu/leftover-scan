from __future__ import annotations

from ..config import get_registry_scopes
from ..matchers.registry_matcher import match_registry_entry
from ..models.finding import Finding, FindingKind
from ..models.scan_request import ScanRequest
from ..scoring.confidence import score_match
from ..utils.registry_utils import coerce_value_text, iter_subkeys, iter_values, open_key, registry_available
from ..utils.warning_utils import ScanWarningCollector, WarningReport


class RegistryScanner:
    def scan(self, request: ScanRequest, excluded_roots: list[str]) -> tuple[list[Finding], WarningReport]:
        del excluded_roots
        findings: list[Finding] = []
        collector = ScanWarningCollector()
        if not registry_available():
            collector.add_message("Registry scan skipped because registry access is unavailable.")
            return findings, collector.finalize()

        for scope in get_registry_scopes():
            findings.extend(
                self._scan_scope(
                    hive_name=scope.hive_name,
                    subkey=scope.subkey,
                    scope_label=scope.label,
                    request=request,
                    shared_area=scope.shared_area,
                    warning_collector=collector,
                )
            )
        return findings, collector.finalize()

    def _scan_scope(
        self,
        *,
        hive_name: str,
        subkey: str,
        scope_label: str,
        request: ScanRequest,
        shared_area: bool,
        warning_collector: ScanWarningCollector,
    ) -> list[Finding]:
        findings: list[Finding] = []
        stack: list[tuple[str, int]] = [(subkey, 0)]
        while stack:
            current_subkey, depth = stack.pop()
            try:
                with open_key(hive_name, current_subkey) as key:
                    matched_value_name = ""
                    matched_value_text = None
                    scored = None
                    for value_name, value_data, _value_type in iter_values(key):
                        value_text = coerce_value_text(value_data)
                        signals = match_registry_entry(
                            f"{hive_name}\\{current_subkey}",
                            value_name,
                            value_text,
                            request.identity,
                        )
                        candidate = score_match(
                            signals,
                            kind=FindingKind.REGISTRY,
                            shared_area=shared_area,
                        )
                        if candidate.actionable and (scored is None or candidate.score > scored.score):
                            matched_value_name = value_name
                            matched_value_text = value_text
                            scored = candidate

                    key_signals = match_registry_entry(
                        f"{hive_name}\\{current_subkey}",
                        None,
                        None,
                        request.identity,
                    )
                    key_score = score_match(
                        key_signals,
                        kind=FindingKind.REGISTRY,
                        shared_area=shared_area,
                    )
                    if key_score.actionable and (scored is None or key_score.score >= scored.score):
                        scored = key_score
                        matched_value_name = ""
                        matched_value_text = None

                    if scored is not None and scored.actionable:
                        details = {}
                        if matched_value_name:
                            details["value_name"] = matched_value_name
                        if matched_value_text:
                            details["value_text"] = matched_value_text[:240]
                        findings.append(
                            Finding(
                                kind=FindingKind.REGISTRY,
                                location=f"{hive_name}\\{current_subkey}",
                                scope=scope_label,
                                confidence=scored.confidence,
                                reasons=scored.reasons,
                                details=details,
                            )
                        )

                    if depth + 1 < request.max_registry_depth:
                        for child_name in iter_subkeys(key):
                            child_subkey = child_name if not current_subkey else f"{current_subkey}\\{child_name}"
                            stack.append((child_subkey, depth + 1))
            except OSError as exc:
                warning_collector.add_scan_exception("registry keys", f"{hive_name}\\{current_subkey}", exc)
        return findings
