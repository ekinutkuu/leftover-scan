from __future__ import annotations

from dataclasses import dataclass

from .app_identity import AppIdentity


@dataclass(frozen=True, slots=True)
class ScanRequest:
    identity: AppIdentity
    include_user_data: bool = False
    include_extended: bool = False
    max_filesystem_depth: int = 4
    max_registry_depth: int = 4
