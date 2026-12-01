from abc import ABC, abstractmethod
from recommender_engine.dimensions.dimension import Dimension


class DimensionSelectionPolicy(ABC):
    @abstractmethod
    def select(self, dimensions: list[Dimension]) -> list[Dimension]:
        pass

