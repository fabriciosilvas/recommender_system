from abc import ABC, abstractmethod

from recommender_engine.dimensions.dimension_result import DimensionResult
from recommender_engine.dimensions.dimension_type_enum import DimensionTypeEnum
from recommender_engine.users import Users


class Dimension(ABC):
    @abstractmethod
    def compute(self, users: Users) -> DimensionResult:
        pass

    @abstractmethod
    def getType(self) -> DimensionTypeEnum:
        pass

