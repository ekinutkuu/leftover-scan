from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class AppIdentity:
    app_name: str
    publisher: str | None = None
    exe_name: str | None = None
    install_path: str | None = None

    def __post_init__(self) -> None:
        if not self.app_name.strip():
            raise ValueError("app_name must not be empty")

    @property
    def exe_stem(self) -> str | None:
        if not self.exe_name:
            return None
        return Path(self.exe_name).stem
