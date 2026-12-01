from recommender_engine.selection.dimension_selection_policy import DimensionSelectionPolicy
from recommender_engine.dimensions.dimension import Dimension
from recommender_engine.dimensions.dimension_type_enum import DimensionTypeEnum

class ExcludeTrustScorePolicy(DimensionSelectionPolicy):
    def select(self, dimensions: list[Dimension]) -> list[Dimension]:
        return [d for d in dimensions if d.getType() != DimensionTypeEnum.TRUST_SCORE]

