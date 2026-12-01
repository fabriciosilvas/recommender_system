from dataclasses import dataclass, field

from incoming_data.user import User
from recommender_engine.dimensions.dimension_result import DimensionResult
from recommender_engine.explanation.recommendation_level import RecommendationLevel


@dataclass
class Recommendation:
    candidate: User
    score: float
    level: RecommendationLevel
    reasons: list[DimensionResult] = field(default_factory=list)
    text: str = ""
    dimensions: list[DimensionResult] = field(default_factory=list)

