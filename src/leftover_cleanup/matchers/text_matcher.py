from __future__ import annotations

from dataclasses import dataclass
import re

from ..models.app_identity import AppIdentity


GENERIC_TOKENS = {
    "app",
    "client",
    "helper",
    "launcher",
    "service",
    "setup",
    "tool",
    "uninstall",
    "update",
    "updater",
}

PUBLISHER_NOISE_TOKENS = GENERIC_TOKENS | {
    "co",
    "company",
    "corp",
    "corporation",
    "digital",
    "entertainment",
    "games",
    "gaming",
    "gmbh",
    "group",
    "holdings",
    "inc",
    "incorporated",
    "interactive",
    "international",
    "limited",
    "llc",
    "ltd",
    "media",
    "network",
    "networks",
    "pte",
    "software",
    "solutions",
    "studio",
    "studios",
    "systems",
    "technologies",
    "technology",
}


def normalize_text(value: str | None) -> str:
    if not value:
        return ""
    lowered = value.casefold()
    lowered = re.sub(r"[^a-z0-9]+", " ", lowered)
    return " ".join(lowered.split())


def tokenize(value: str | None) -> tuple[str, ...]:
    normalized = normalize_text(value)
    if not normalized:
        return ()
    return tuple(dict.fromkeys(normalized.split()))


def significant_tokens(value: str | None, *, noise_tokens: set[str] | None = None) -> tuple[str, ...]:
    blocked_tokens = noise_tokens or GENERIC_TOKENS
    tokens = [token for token in tokenize(value) if len(token) >= 3 and token not in blocked_tokens]
    if tokens:
        return tuple(tokens)
    return tuple(token for token in tokenize(value) if len(token) >= 3)


@dataclass(frozen=True, slots=True)
class MatchSignals:
    exact_app_name: bool = False
    partial_app_name: bool = False
    publisher_match: bool = False
    exe_match: bool = False
    matched_terms: tuple[str, ...] = ()
    matched_fields: tuple[str, ...] = ()
    generic_only: bool = False

    def has_match(self) -> bool:
        return self.exact_app_name or self.partial_app_name or self.publisher_match or self.exe_match


def match_text(candidate_text: str | None, identity: AppIdentity, field_name: str) -> MatchSignals:
    normalized_candidate = normalize_text(candidate_text)
    if not normalized_candidate:
        return MatchSignals()

    candidate_tokens = set(tokenize(candidate_text))
    app_name = normalize_text(identity.app_name)
    app_tokens = set(significant_tokens(identity.app_name))
    publisher_tokens = set(significant_tokens(identity.publisher, noise_tokens=PUBLISHER_NOISE_TOKENS))
    exe_name = normalize_text(identity.exe_stem)

    exact_app_name = bool(app_name) and normalized_candidate == app_name
    partial_app_name = False
    if app_name:
        partial_app_name = app_name in normalized_candidate
    if not partial_app_name and app_tokens:
        partial_app_name = app_tokens.issubset(candidate_tokens) or bool(app_tokens & candidate_tokens)

    publisher_match = _publisher_matches_candidate(publisher_tokens, candidate_tokens)
    exe_match = bool(exe_name and (normalized_candidate == exe_name or exe_name in normalized_candidate))

    matched_terms: set[str] = set()
    if exact_app_name or partial_app_name:
        matched_terms.update(app_tokens or set(tokenize(identity.app_name)))
    if publisher_match:
        matched_terms.update(publisher_tokens)
    if exe_match and exe_name:
        matched_terms.add(exe_name)

    generic_only = bool(matched_terms) and all(token in GENERIC_TOKENS for token in matched_terms)
    matched_fields = (field_name,) if matched_terms else ()
    return MatchSignals(
        exact_app_name=exact_app_name,
        partial_app_name=partial_app_name,
        publisher_match=publisher_match,
        exe_match=exe_match,
        matched_terms=tuple(sorted(matched_terms)),
        matched_fields=matched_fields,
        generic_only=generic_only,
    )


def merge_signals(*signals: MatchSignals) -> MatchSignals:
    filtered = [signal for signal in signals if signal.has_match()]
    if not filtered:
        return MatchSignals()
    matched_terms = sorted({term for signal in filtered for term in signal.matched_terms})
    matched_fields = sorted({field for signal in filtered for field in signal.matched_fields})
    return MatchSignals(
        exact_app_name=any(signal.exact_app_name for signal in filtered),
        partial_app_name=any(signal.partial_app_name for signal in filtered),
        publisher_match=any(signal.publisher_match for signal in filtered),
        exe_match=any(signal.exe_match for signal in filtered),
        matched_terms=tuple(matched_terms),
        matched_fields=tuple(matched_fields),
        generic_only=all(signal.generic_only for signal in filtered),
    )


def _publisher_matches_candidate(
    publisher_tokens: set[str],
    candidate_tokens: set[str],
) -> bool:
    if not publisher_tokens:
        return False
    matched_tokens = publisher_tokens & candidate_tokens
    if len(publisher_tokens) == 1:
        return bool(matched_tokens)
    return len(matched_tokens) >= 2
