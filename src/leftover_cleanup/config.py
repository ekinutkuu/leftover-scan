from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .utils.windows_env import WindowsEnvironment


@dataclass(frozen=True, slots=True)
class FilesystemScope:
    label: str
    path: Path
    risky_user_data: bool = False
    shared_area: bool = False


@dataclass(frozen=True, slots=True)
class RegistryScope:
    label: str
    hive_name: str
    subkey: str
    shared_area: bool = False


def get_filesystem_scopes(
    environment: WindowsEnvironment,
    *,
    include_user_data: bool = False,
    include_extended: bool = False,
) -> list[FilesystemScope]:
    scopes = [
        FilesystemScope("roaming_appdata", environment.app_data),
        FilesystemScope("local_appdata", environment.local_app_data),
        FilesystemScope("local_low", environment.local_low),
        FilesystemScope("local_temp", environment.local_temp),
        FilesystemScope("virtual_store", environment.virtual_store),
        FilesystemScope("program_data", environment.program_data, shared_area=True),
        FilesystemScope("user_temp", environment.temp),
        FilesystemScope("windows_temp", environment.windows_temp, shared_area=True),
        FilesystemScope("user_start_menu", environment.user_start_menu_programs, shared_area=True),
        FilesystemScope("common_start_menu", environment.common_start_menu_programs, shared_area=True),
        FilesystemScope("user_desktop", environment.desktop, shared_area=True),
        FilesystemScope("public_desktop", environment.public_desktop, shared_area=True),
    ]
    if include_extended:
        scopes.extend(
            [
                FilesystemScope("local_service_local", environment.local_service_local),
                FilesystemScope("local_service_roaming", environment.local_service_roaming),
                FilesystemScope("network_service_local", environment.network_service_local),
                FilesystemScope("network_service_roaming", environment.network_service_roaming),
                FilesystemScope("packages", environment.packages_root, shared_area=True),
                FilesystemScope("crash_dumps", environment.crash_dumps, shared_area=True),
            ]
        )
    if include_user_data:
        scopes.extend(
            [
                FilesystemScope("documents", environment.documents, risky_user_data=True),
                FilesystemScope("saved_games", environment.saved_games, risky_user_data=True),
                FilesystemScope("pictures", environment.pictures, risky_user_data=True),
                FilesystemScope("downloads", environment.downloads, risky_user_data=True),
            ]
        )
        if environment.onedrive_documents is not None:
            scopes.append(
                FilesystemScope(
                    "onedrive_documents",
                    environment.onedrive_documents,
                    risky_user_data=True,
                )
            )
    return scopes


def get_registry_scopes() -> list[RegistryScope]:
    return [
        RegistryScope("hkcu_software", "HKCU", r"Software"),
        RegistryScope("hklm_software", "HKLM", r"Software", shared_area=True),
        RegistryScope("hklm_wow6432_software", "HKLM", r"Software\WOW6432Node", shared_area=True),
        RegistryScope("hkcu_uninstall", "HKCU", r"Software\Microsoft\Windows\CurrentVersion\Uninstall"),
        RegistryScope("hklm_uninstall", "HKLM", r"Software\Microsoft\Windows\CurrentVersion\Uninstall", shared_area=True),
        RegistryScope(
            "hklm_wow6432_uninstall",
            "HKLM",
            r"Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall",
            shared_area=True,
        ),
        RegistryScope("hkcu_classes", "HKCU", r"Software\Classes"),
        RegistryScope("hklm_classes", "HKLM", r"Software\Classes", shared_area=True),
        RegistryScope("hkcr", "HKCR", ""),
        RegistryScope("hkcu_run", "HKCU", r"Software\Microsoft\Windows\CurrentVersion\Run", shared_area=True),
        RegistryScope("hklm_run", "HKLM", r"Software\Microsoft\Windows\CurrentVersion\Run", shared_area=True),
        RegistryScope("hkcu_run_once", "HKCU", r"Software\Microsoft\Windows\CurrentVersion\RunOnce", shared_area=True),
        RegistryScope("hklm_run_once", "HKLM", r"Software\Microsoft\Windows\CurrentVersion\RunOnce", shared_area=True),
        RegistryScope(
            "hkcu_startup_approved",
            "HKCU",
            r"Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved",
            shared_area=True,
        ),
        RegistryScope(
            "hklm_startup_approved",
            "HKLM",
            r"Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved",
            shared_area=True,
        ),
        RegistryScope(
            "hkcu_app_paths",
            "HKCU",
            r"Software\Microsoft\Windows\CurrentVersion\App Paths",
            shared_area=True,
        ),
        RegistryScope(
            "hklm_app_paths",
            "HKLM",
            r"Software\Microsoft\Windows\CurrentVersion\App Paths",
            shared_area=True,
        ),
    ]


def get_service_registry_scope() -> RegistryScope:
    return RegistryScope("services", "HKLM", r"SYSTEM\CurrentControlSet\Services", shared_area=True)
