from __future__ import annotations

from pathlib import Path
import subprocess

from ..matchers.text_matcher import match_text, merge_signals
from ..models.app_identity import AppIdentity
from ..utils.path_utils import dedupe_paths, to_install_root
from ..utils.windows_env import WindowsEnvironment


class ShortcutInspector:
    def __init__(self, environment: WindowsEnvironment) -> None:
        self.environment = environment

    def find_install_roots(self, identity: AppIdentity) -> tuple[list[str], list[str]]:
        warnings: list[str] = []
        candidates: list[str] = []
        shortcut_dirs = [
            self.environment.user_start_menu_programs,
            self.environment.common_start_menu_programs,
            self.environment.desktop,
            self.environment.public_desktop,
        ]
        for directory in shortcut_dirs:
            if not directory.exists():
                continue
            for shortcut_path in directory.rglob("*.lnk"):
                signals = merge_signals(
                    match_text(shortcut_path.stem, identity, "shortcut_name"),
                    match_text(shortcut_path.name, identity, "shortcut_file"),
                )
                if not signals.has_match():
                    continue
                target_path, error = self._resolve_shortcut_target(shortcut_path)
                if error is not None:
                    warnings.append(error)
                    continue
                install_root = to_install_root(target_path)
                if install_root:
                    candidates.append(install_root)
        return dedupe_paths(candidates), warnings

    def _resolve_shortcut_target(self, shortcut_path: Path) -> tuple[str | None, str | None]:
        command = _build_shortcut_resolution_command(shortcut_path)
        try:
            result = subprocess.run(
                ["powershell", "-NoProfile", "-Command", command],
                capture_output=True,
                text=True,
                timeout=5,
                check=False,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            return None, f"Could not inspect shortcut {shortcut_path}: {exc}"
        target = result.stdout.strip()
        if result.returncode != 0 or not target:
            stderr = result.stderr.strip() or "empty shortcut target"
            return None, f"Could not inspect shortcut {shortcut_path}: {stderr}"
        return target, None


def _build_shortcut_resolution_command(shortcut_path: Path) -> str:
    escaped_path = str(shortcut_path).replace("'", "''")
    return (
        "$wsh = New-Object -ComObject WScript.Shell; "
        f"$shortcut = $wsh.CreateShortcut('{escaped_path}'); "
        "$shortcut.TargetPath"
    )
