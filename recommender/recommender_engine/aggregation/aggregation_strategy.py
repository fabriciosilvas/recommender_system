from abc import ABC, abstractmethod

from recommender_engine.dimensions.dimension_result import DimensionResult
from recommender_engine.weight_config import WeightConfig


class AggregationStrategy(ABC):
    @abstractmethod
    def aggregate(self, results: list[DimensionResult], weights: WeightConfig) -> float | None:
        pass

