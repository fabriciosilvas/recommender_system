from recommender_engine.dimensions.dimension_result import DimensionResult
from recommender_engine.dimensions.dimension_type_enum import DimensionTypeEnum
from recommender_engine.explanation.evidence_level import EvidenceLevel
from recommender_engine.explanation.level_thresholds import LevelThresholds
from recommender_engine.explanation.recommendation import Recommendation
from recommender_engine.explanation.recommendation_level import RecommendationLevel
from recommender_engine.explanation.text import capitalize_first
from recommender_engine.weight_config import WeightConfig

HIDDEN_BY_DEFAULT = frozenset({DimensionTypeEnum.TRUST_SCORE})


class ExplanationBuilder:
    def __init__(
        self,
        thresholds: LevelThresholds = LevelThresholds(),
        max_reasons: int = 3,
        hidden_dimensions: frozenset = HIDDEN_BY_DEFAULT,
    ):
        self.thresholds = thresholds
        self.max_reasons = max_reasons
        self.hidden_dimensions = hidden_dimensions

    def build(self, candidate, score: float, results: list[DimensionResult],
              weights: WeightConfig) -> Recommendation:
        applicable = [e for e in results if e.value is not None]
        total = sum(weights.getWeight(e.dimension_type) for e in applicable)
        for e in applicable:
            w = weights.getWeight(e.dimension_type)
            e.contribution = (w * e.value / total) if total > 0 else 0.0

        level = self.thresholds.level_for(score)
        reasons = sorted(
            (e for e in applicable
             if e.reason and e.level != EvidenceLevel.NO_DATA
             and e.dimension_type not in self.hidden_dimensions
             and weights.getWeight(e.dimension_type) > 0),
            key=lambda e: e.contribution, reverse=True,
        )[: self.max_reasons]

        return Recommendation(candidate=candidate, score=score, level=level, reasons=reasons,
                              text=self.render(level, reasons), dimensions=list(results))

    @staticmethod
    def render(level: RecommendationLevel, reasons: list[DimensionResult]) -> str:
        head = f"{level.label}."
        if not reasons:
            return head
        body = "; ".join(r.reason for r in reasons)
        return f"{head} {capitalize_first(body)}."

