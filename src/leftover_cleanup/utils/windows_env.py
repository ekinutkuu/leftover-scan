from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path


@dataclass(frozen=True, slots=True)
class WindowsEnvironment:
    user_profile: Path
    app_data: Path
    local_app_data: Path
    program_data: Path
    temp: Path
    windows_dir: Path
    public_root: Path
    onedrive_root: Path | None

    @property
    def local_low(self) -> Path:
        return self.local_app_data / "LocalLow"

    @property
    def local_temp(self) -> Path:
        return self.local_app_data / "Temp"

    @property
    def virtual_store(self) -> Path:
        return self.local_app_data / "VirtualStore"

    @property
    def windows_temp(self) -> Path:
        return self.windows_dir / "Temp"

    @property
    def user_start_menu_programs(self) -> Path:
        return self.app_data / "Microsoft" / "Windows" / "Start Menu" / "Programs"

    @property
    def common_start_menu_programs(self) -> Path:
        return self.program_data / "Microsoft" / "Windows" / "Start Menu" / "Programs"

    @property
    def desktop(self) -> Path:
        return self.user_profile / "Desktop"

    @property
    def public_desktop(self) -> Path:
        return self.public_root / "Desktop"

    @property
    def documents(self) -> Path:
        return self.user_profile / "Documents"

    @property
    def saved_games(self) -> Path:
        return self.user_profile / "Saved Games"

    @property
    def pictures(self) -> Path:
        return self.user_profile / "Pictures"

    @property
    def downloads(self) -> Path:
        return self.user_profile / "Downloads"

    @property
    def onedrive_documents(self) -> Path | None:
        if self.onedrive_root is None:
            return None
        return self.onedrive_root / "Documents"

    @property
    def packages_root(self) -> Path:
        return self.local_app_data / "Packages"

    @property
    def crash_dumps(self) -> Path:
        return self.local_app_data / "CrashDumps"

    @property
    def local_service_local(self) -> Path:
        return self.windows_dir / "ServiceProfiles" / "LocalService" / "AppData" / "Local"

    @property
    def local_service_roaming(self) -> Path:
        return self.windows_dir / "ServiceProfiles" / "LocalService" / "AppData" / "Roaming"

    @property
    def network_service_local(self) -> Path:
        return self.windows_dir / "ServiceProfiles" / "NetworkService" / "AppData" / "Local"

    @property
    def network_service_roaming(self) -> Path:
        return self.windows_dir / "ServiceProfiles" / "NetworkService" / "AppData" / "Roaming"

    @property
    def tasks_root(self) -> Path:
        return self.windows_dir / "System32" / "Tasks"


def get_windows_environment() -> WindowsEnvironment:
    user_profile = Path(os.environ.get("USERPROFILE", str(Path.home())))
    app_data = Path(os.environ.get("APPDATA", str(user_profile / "AppData" / "Roaming")))
    local_app_data = Path(os.environ.get("LOCALAPPDATA", str(user_profile / "AppData" / "Local")))
    program_data = Path(os.environ.get("ProgramData", r"C:\ProgramData"))
    temp = Path(os.environ.get("TEMP", str(local_app_data / "Temp")))
    windows_dir = Path(os.environ.get("WINDIR", r"C:\Windows"))
    public_root = Path(os.environ.get("PUBLIC", r"C:\Users\Public"))
    onedrive_value = os.environ.get("OneDrive")
    onedrive_root = Path(onedrive_value) if onedrive_value else None
    return WindowsEnvironment(
        user_profile=user_profile,
        app_data=app_data,
        local_app_data=local_app_data,
        program_data=program_data,
        temp=temp,
        windows_dir=windows_dir,
        public_root=public_root,
        onedrive_root=onedrive_root,
    )
