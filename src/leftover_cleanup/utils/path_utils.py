from __future__ import annotations

import os
from pathlib import Path, PureWindowsPath
import re


_EXECUTABLE_PATTERN = re.compile(
    r"([A-Za-z]:\\[^\"\r\n]+?\.(?:exe|com|cmd|bat|msi))",
    re.IGNORECASE,
)

_BROAD_ROOTS = {
    r"c:\program files",
    r"c:\program files (x86)",
    r"c:\programdata",
    r"c:\windows",
}


def normalize_path(raw_path: str | Path) -> Path:
    path_text = str(raw_path).strip().strip('"')
    expanded = os.path.expandvars(os.path.expanduser(path_text))
    return Path(expanded)


def canonicalize_path(raw_path: str | Path) -> Path:
    path = normalize_path(raw_path)
    try:
        return path.resolve(strict=False)
    except OSError:
        return Path(os.path.abspath(path))


def path_key(raw_path: str | Path) -> str:
    pure = PureWindowsPath(str(canonicalize_path(raw_path)))
    return str(pure).rstrip("\\/").casefold()


def is_path_within(candidate_path: str | Path, roots: list[str]) -> bool:
    candidate_key = path_key(candidate_path)
    for root in roots:
        root_key = path_key(root)
        if candidate_key == root_key or candidate_key.startswith(root_key.rstrip("\\") + "\\"):
            return True
    return False


def dedupe_paths(paths: list[str | Path]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for raw_path in paths:
        key = path_key(raw_path)
        if key in seen:
            continue
        seen.add(key)
        result.append(str(canonicalize_path(raw_path)))
    return result


def extract_executable_path(raw_text: str | None) -> str | None:
    if not raw_text:
        return None
    text = raw_text.strip()
    if text.startswith('"'):
        closing_quote = text.find('"', 1)
        if closing_quote > 1:
            return str(canonicalize_path(text[1:closing_quote]))
    match = _EXECUTABLE_PATTERN.search(text)
    if match is None:
        return None
    return str(canonicalize_path(match.group(1)))


def to_install_root(raw_path: str | None) -> str | None:
    if not raw_path:
        return None
    path = canonicalize_path(raw_path)
    if path.suffix:
        path = path.parent
    return str(path)


def is_broad_system_root(raw_path: str | Path) -> bool:
    return path_key(raw_path) in _BROAD_ROOTS
