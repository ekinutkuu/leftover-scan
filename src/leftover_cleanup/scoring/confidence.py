from __future__ import annotations

from dataclasses import dataclass

from ..matchers.text_matcher import MatchSignals
from ..models.finding import ConfidenceLevel, FindingKind


@dataclass(frozen=True, slots=True)
class ScoredMatch:
    confidence: ConfidenceLevel
    score: int
    actionable: bool
    reasons: tuple[str, ...]


def score_match(
    signals: MatchSignals,
    *,
    kind: FindingKind,
    risky_user_data: bool = False,
    shared_area: bool = False,
) -> ScoredMatch:
    if not signals.has_match():
        return ScoredMatch(ConfidenceLevel.LOW, 0, False, ())

    score = 0
    reasons: list[str] = []

    if signals.exact_app_name:
        score += 5
        reasons.append("exact app name match")
    elif signals.partial_app_name:
        score += 3
        reasons.append("app name match")

    if signals.exe_match:
        score += 4
        reasons.append("executable name match")

    if signals.publisher_match:
        score += 2
        reasons.append("publisher match")

    if len(signals.matched_fields) >= 2:
        score += 1
        reasons.append("matched in multiple fields")

    if kind in {FindingKind.TASK, FindingKind.SERVICE} and (signals.exact_app_name or signals.exe_match):
        score += 1

    if risky_user_data:
        score -= 1
    if shared_area:
        score -= 1
    if signals.generic_only:
        score -= 2

    if score >= 7:
        confidence = ConfidenceLevel.HIGH
    elif score >= 4:
        confidence = ConfidenceLevel.MEDIUM
    else:
        confidence = ConfidenceLevel.LOW

    actionable = score >= 2 and not (
        signals.generic_only
        and not (signals.exact_app_name or signals.exe_match or signals.publisher_match)
    )
    return ScoredMatch(confidence, score, actionable, tuple(reasons))
