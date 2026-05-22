from __future__ import annotations

from pathlib import Path

from ..models.app_identity import AppIdentity
from ..utils.path_utils import is_path_within
from .text_matcher import MatchSignals, match_text, merge_signals


def match_path(candidate_path: str, identity: AppIdentity) -> MatchSignals:
    path_obj = Path(candidate_path)
    return merge_signals(
        match_text(path_obj.name, identity, "path_name"),
        match_text(path_obj.stem, identity, "path_stem"),
        match_text(str(path_obj), identity, "full_path"),
    )


def is_excluded_path(candidate_path: str, excluded_roots: list[str]) -> bool:
    return is_path_within(candidate_path, excluded_roots)
