from __future__ import annotations

from dataclasses import dataclass, field

from .app_identity import AppIdentity
from .finding import Finding


@dataclass(slots=True)
class ScanResult:
    identity: AppIdentity
    discovered_install_roots: list[str] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    verbose_warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {
            "identity": {
                "app_name": self.identity.app_name,
                "publisher": self.identity.publisher,
                "exe_name": self.identity.exe_name,
                "install_path": self.identity.install_path,
            },
            "discovered_install_roots": list(self.discovered_install_roots),
            "findings": [finding.to_dict() for finding in self.findings],
            "warnings": list(self.warnings),
            "verbose_warnings": list(self.verbose_warnings),
            "errors": list(self.errors),
        }
