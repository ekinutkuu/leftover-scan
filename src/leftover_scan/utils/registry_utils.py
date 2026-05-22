from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

try:
    import winreg
except ImportError:  # pragma: no cover - exercised only off Windows.
    winreg = None


if winreg is not None:
    _HIVES = {
        "HKCU": winreg.HKEY_CURRENT_USER,
        "HKLM": winreg.HKEY_LOCAL_MACHINE,
        "HKCR": winreg.HKEY_CLASSES_ROOT,
    }
else:
    _HIVES = {}


def registry_available() -> bool:
    return winreg is not None


@contextmanager
def open_key(hive_name: str, subkey: str):
    if winreg is None:
        raise RuntimeError("Windows registry is not available on this platform.")
    hive = _HIVES[hive_name]
    key = winreg.OpenKey(hive, subkey, 0, winreg.KEY_READ)
    try:
        yield key
    finally:
        winreg.CloseKey(key)


def iter_subkeys(key) -> Iterator[str]:
    index = 0
    while True:
        try:
            yield winreg.EnumKey(key, index)
        except OSError:
            break
        index += 1


def iter_values(key) -> Iterator[tuple[str, object, int]]:
    index = 0
    while True:
        try:
            yield winreg.EnumValue(key, index)
        except OSError:
            break
        index += 1


def read_value(key, value_name: str | None) -> object | None:
    try:
        return winreg.QueryValueEx(key, value_name)[0]
    except (OSError, TypeError):
        pass
    try:
        return winreg.QueryValue(key, value_name)
    except OSError:
        return None


def coerce_value_text(value: object) -> str | None:
    if isinstance(value, str):
        return value
    if isinstance(value, (list, tuple)):
        string_values = [item for item in value if isinstance(item, str)]
        if string_values:
            return "; ".join(string_values)
    return None
