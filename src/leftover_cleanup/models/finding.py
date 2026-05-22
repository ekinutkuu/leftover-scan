from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class FindingKind(str, Enum):
    FILESYSTEM = "filesystem"
    REGISTRY = "registry"
    TASK = "task"
    SERVICE = "service"


class ConfidenceLevel(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


_CONFIDENCE_ORDER = {
    ConfidenceLevel.HIGH: 3,
    ConfidenceLevel.MEDIUM: 2,
    ConfidenceLevel.LOW: 1,
}


@dataclass(frozen=True, slots=True)
class Finding:
    kind: FindingKind
    location: str
    scope: str
    confidence: ConfidenceLevel
    reasons: tuple[str, ...]
    details: dict[str, str] = field(default_factory=dict)

    def merged_with(self, other: "Finding") -> "Finding":
        winner = self if _CONFIDENCE_ORDER[self.confidence] >= _CONFIDENCE_ORDER[other.confidence] else other
        merged_reasons = tuple(sorted(set(self.reasons) | set(other.reasons)))
        merged_details = dict(self.details)
        merged_details.update(other.details)
        return Finding(
            kind=winner.kind,
            location=winner.location,
            scope=winner.scope,
            confidence=winner.confidence,
            reasons=merged_reasons,
            details=merged_details,
        )

    def to_dict(self) -> dict[str, object]:
        return {
            "kind": self.kind.value,
            "location": self.location,
            "scope": self.scope,
            "confidence": self.confidence.value,
            "reasons": list(self.reasons),
            "details": dict(self.details),
        }
