from recommender_engine.selection.dimension_selection_policy import DimensionSelectionPolicy
from recommender_engine.dimensions.dimension import Dimension

class AllDimensionsPolicy(DimensionSelectionPolicy):
    def select(self, dimensions: list[Dimension]) -> list[Dimension]:
        return list(dimensions)

