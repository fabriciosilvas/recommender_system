from enum import Enum


class RecommendationLevel(Enum):
    HIGHLY_RECOMMENDED = 3
    RECOMMENDED = 2
    SLIGHTLY_RECOMMENDED = 1

    @property
    def label(self) -> str:
        return {
            RecommendationLevel.HIGHLY_RECOMMENDED: "Altamente recomendado",
            RecommendationLevel.RECOMMENDED: "Recomendado",
            RecommendationLevel.SLIGHTLY_RECOMMENDED: "Pouco recomendado",
        }[self]

