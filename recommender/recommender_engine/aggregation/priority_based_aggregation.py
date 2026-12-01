from recommender_engine.aggregation.aggregation_strategy import AggregationStrategy
from recommender_engine.dimensions.dimension_result import DimensionResult
from recommender_engine.dimensions.dimension_type_enum import DimensionTypeEnum
from recommender_engine.weight_config import WeightConfig


class PriorityBasedAggregation(AggregationStrategy):
    def __init__(self, priority_order: list[DimensionTypeEnum]):
        self.priority_order = priority_order

    def aggregate(self, results: list[DimensionResult], weights: WeightConfig) -> float | None:
        by_type = {r.dimension_type: r for r in results}
        for dim_type in self.priority_order:
            result = by_type.get(dim_type)
            if result is not None and result.value is not None:
                return result.value
        return None

