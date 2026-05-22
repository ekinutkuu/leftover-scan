from __future__ import annotations

from dataclasses import dataclass, field

from ..models.app_identity import AppIdentity
from ..utils.path_utils import dedupe_paths, extract_executable_path, is_broad_system_root, to_install_root
from ..utils.registry_utils import open_key, read_value, registry_available
from ..utils.warning_utils import is_not_found_error
from ..utils.windows_env import WindowsEnvironment
from .shortcut_inspector import ShortcutInspector
from .uninstall_registry_reader import UninstallRegistryReader


@dataclass(slots=True)
class InstallRootDetection:
    roots: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


class InstallRootDetector:
    def __init__(self, environment: WindowsEnvironment) -> None:
        self.environment = environment
        self.uninstall_reader = UninstallRegistryReader()
        self.shortcut_inspector = ShortcutInspector(environment)

    def detect(self, identity: AppIdentity) -> InstallRootDetection:
        candidates: list[str] = []
        warnings: list[str] = []

        if identity.install_path:
            install_root = to_install_root(identity.install_path)
            if install_root:
                candidates.append(install_root)

        uninstall_entries, uninstall_warnings = self.uninstall_reader.find_matching_entries(identity)
        warnings.extend(uninstall_warnings)
        for entry in uninstall_entries:
            for raw_value in (entry.install_location, entry.display_icon, entry.uninstall_string):
                install_root = _coerce_install_root(raw_value)
                if install_root:
                    candidates.append(install_root)

        app_path_roots, app_path_warnings = self._discover_from_app_paths(identity)
        warnings.extend(app_path_warnings)
        candidates.extend(app_path_roots)

        shortcut_roots, shortcut_warnings = self.shortcut_inspector.find_install_roots(identity)
        warnings.extend(shortcut_warnings)
        candidates.extend(shortcut_roots)

        filtered = [path for path in dedupe_paths(candidates) if not is_broad_system_root(path)]
        return InstallRootDetection(roots=filtered, warnings=warnings)

    def _discover_from_app_paths(self, identity: AppIdentity) -> tuple[list[str], list[str]]:
        if not registry_available() or not identity.exe_name:
            return [], []

        warnings: list[str] = []
        exe_name = identity.exe_name
        candidates: list[str] = []
        app_path_roots = [
            ("HKCU", fr"Software\Microsoft\Windows\CurrentVersion\App Paths\{exe_name}"),
            ("HKLM", fr"Software\Microsoft\Windows\CurrentVersion\App Paths\{exe_name}"),
        ]
        for hive_name, subkey in app_path_roots:
            try:
                with open_key(hive_name, subkey) as key:
                    default_value = read_value(key, None)
                    path_value = read_value(key, "Path")
            except OSError as exc:
                if not is_not_found_error(exc):
                    warnings.append(f"Could not inspect App Paths key {hive_name}\\{subkey}: {exc}")
                continue
            for raw_value in (default_value, path_value):
                install_root = _coerce_install_root(raw_value if isinstance(raw_value, str) else None)
                if install_root:
                    candidates.append(install_root)
        return dedupe_paths(candidates), warnings


def _coerce_install_root(raw_value: str | None) -> str | None:
    if not raw_value:
        return None
    direct_root = to_install_root(raw_value)
    if direct_root and not is_broad_system_root(direct_root):
        return direct_root
    executable_path = extract_executable_path(raw_value)
    if executable_path:
        return to_install_root(executable_path)
    return None
