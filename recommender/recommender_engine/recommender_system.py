from incoming_data.collaboration import Collaboration
from incoming_data.user import User
from recommender_engine.aggregation.aggregation_strategy import AggregationStrategy
from recommender_engine.dimensions.dimension import Dimension
from recommender_engine.explanation.explanation_builder import ExplanationBuilder
from recommender_engine.explanation.recommendation import Recommendation
from recommender_engine.selection.dimension_selection_policy import DimensionSelectionPolicy
from recommender_engine.users import Users
from recommender_engine.weight_config import WeightConfig


class RecommenderSystem:
    def __init__(
        self,
        aggregation: AggregationStrategy,
        dimension_selector: DimensionSelectionPolicy,
        dimensions: list[Dimension],
        weights: WeightConfig,
        trustor: User,
        candidates: list[User],
        collaboration_history: list[Collaboration],
        explanation_builder: ExplanationBuilder | None = None,
    ):
        self.aggregation = aggregation
        self.dimension_selector = dimension_selector
        self.dimensions = dimensions
        self.weights = weights
        self.trustor = trustor
        self.candidates = candidates
        self.collaboration_history = collaboration_history
        self.explanation_builder = explanation_builder or ExplanationBuilder()

    def recommend(self) -> list[Recommendation]:
        active_dimensions = self.dimension_selector.select(self.dimensions)
        recommendations: list[Recommendation] = []
        for candidate in self.candidates:
            users = Users(
                trustor=self.trustor,
                trustee=candidate,
                collaboration_history=self.collaboration_history,
            )
            results = [dimension.compute(users) for dimension in active_dimensions]
            score = self.aggregation.aggregate(results, self.weights)
            if score is None:
                continue
            recommendations.append(self.explanation_builder.build(candidate, score, results, self.weights))
        return sorted(recommendations, key=lambda r: r.score, reverse=True)

