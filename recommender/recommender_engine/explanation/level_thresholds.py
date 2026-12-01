from dataclasses import dataclass

from recommender_engine.explanation.recommendation_level import RecommendationLevel


@dataclass(frozen=True)
class LevelThresholds:
    recommended: float = 0.33
    highly_recommended: float = 0.66

    def level_for(self, score: float) -> RecommendationLevel:
        if score > self.highly_recommended:
            return RecommendationLevel.HIGHLY_RECOMMENDED
        if score > self.recommended:
            return RecommendationLevel.RECOMMENDED
        return RecommendationLevel.SLIGHTLY_RECOMMENDED

