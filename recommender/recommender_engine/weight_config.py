from recommender_engine.dimensions.dimension_type_enum import DimensionTypeEnum

class WeightConfig:
    def __init__(self, weights: dict[DimensionTypeEnum, float]):
        self.weights = weights

    def getWeight(self, dimension_type: DimensionTypeEnum) -> float:
        return self.weights.get(dimension_type, 0.0)

    def getAll(self) -> dict[DimensionTypeEnum, float]:
        return self.weights

