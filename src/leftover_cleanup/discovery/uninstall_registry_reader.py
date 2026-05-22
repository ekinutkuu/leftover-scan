from __future__ import annotations

from dataclasses import dataclass

from ..matchers.text_matcher import match_text, merge_signals
from ..models.app_identity import AppIdentity
from ..models.finding import FindingKind
from ..scoring.confidence import score_match
from ..utils.registry_utils import iter_subkeys, open_key, read_value, registry_available


UNINSTALL_LOCATIONS = [
    ("HKCU", r"Software\Microsoft\Windows\CurrentVersion\Uninstall"),
    ("HKLM", r"Software\Microsoft\Windows\CurrentVersion\Uninstall"),
    ("HKLM", r"Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
]


@dataclass(frozen=True, slots=True)
class UninstallEntry:
    hive_name: str
    key_path: str
    display_name: str | None
    publisher: str | None
    install_location: str | None
    uninstall_string: str | None
    display_icon: str | None


class UninstallRegistryReader:
    def find_matching_entries(self, identity: AppIdentity) -> tuple[list[UninstallEntry], list[str]]:
        if not registry_available():
            return [], ["Registry access is unavailable on this platform."]

        warnings: list[str] = []
        matches: list[UninstallEntry] = []
        for hive_name, parent_path in UNINSTALL_LOCATIONS:
            try:
                with open_key(hive_name, parent_path) as parent_key:
                    for subkey_name in iter_subkeys(parent_key):
                        entry_path = f"{parent_path}\\{subkey_name}"
                        try:
                            with open_key(hive_name, entry_path) as entry_key:
                                entry = UninstallEntry(
                                    hive_name=hive_name,
                                    key_path=f"{hive_name}\\{entry_path}",
                                    display_name=_string_value(entry_key, "DisplayName"),
                                    publisher=_string_value(entry_key, "Publisher"),
                                    install_location=_string_value(entry_key, "InstallLocation"),
                                    uninstall_string=_string_value(entry_key, "UninstallString"),
                                    display_icon=_string_value(entry_key, "DisplayIcon"),
                                )
                        except OSError as exc:
                            warnings.append(f"Could not read uninstall entry {hive_name}\\{entry_path}: {exc}")
                            continue
                        if _entry_matches(entry, identity):
                            matches.append(entry)
            except OSError as exc:
                warnings.append(f"Could not read uninstall registry root {hive_name}\\{parent_path}: {exc}")
        return matches, warnings


def _entry_matches(entry: UninstallEntry, identity: AppIdentity) -> bool:
    signals = merge_signals(
        match_text(entry.display_name, identity, "display_name"),
        match_text(entry.publisher, identity, "publisher"),
        match_text(entry.uninstall_string, identity, "uninstall_string"),
        match_text(entry.display_icon, identity, "display_icon"),
    )
    scored = score_match(signals, kind=FindingKind.REGISTRY, shared_area=True)
    return scored.actionable


def _string_value(entry_key, value_name: str) -> str | None:
    value = read_value(entry_key, value_name)
    return value if isinstance(value, str) and value.strip() else None
