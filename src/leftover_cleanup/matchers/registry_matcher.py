from __future__ import annotations

from ..models.app_identity import AppIdentity
from .text_matcher import MatchSignals, match_text, merge_signals


def match_registry_entry(
    key_path: str,
    value_name: str | None,
    value_text: str | None,
    identity: AppIdentity,
) -> MatchSignals:
    return merge_signals(
        match_text(key_path, identity, "registry_key"),
        match_text(value_name, identity, "registry_value_name"),
        match_text(value_text, identity, "registry_value"),
    )
