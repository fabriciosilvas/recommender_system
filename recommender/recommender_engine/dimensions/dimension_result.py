from dataclasses import dataclass, field

from recommender_engine.dimensions.dimension_type_enum import DimensionTypeEnum
from recommender_engine.explanation.evidence_level import EvidenceLevel


@dataclass
class DimensionResult:
    dimension_type: DimensionTypeEnum
    value: float | None
    level: EvidenceLevel
    reason: str | None = None
    evidence: dict = field(default_factory=dict)
    contribution: float = 0.0

