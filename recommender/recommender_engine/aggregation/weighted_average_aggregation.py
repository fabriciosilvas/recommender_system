from recommender_engine.aggregation.aggregation_strategy import AggregationStrategy
from recommender_engine.dimensions.dimension_result import DimensionResult
from recommender_engine.weight_config import WeightConfig


class WeightedAverageAggregation(AggregationStrategy):
    def aggregate(self, results: list[DimensionResult], weights: WeightConfig) -> float | None:
        applicable = [r for r in results if r.value is not None]
        if not applicable:
            return None
        dim_weights = [weights.getWeight(r.dimension_type) for r in applicable]
        total = sum(dim_weights)
        if total == 0:
            raise ValueError("Weight sum is equal to 0.")
        return sum(r.value * w for r, w in zip(applicable, dim_weights)) / total

