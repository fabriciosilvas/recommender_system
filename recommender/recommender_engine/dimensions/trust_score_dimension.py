import math

from recommender_engine.dimensions.dimension import Dimension
from recommender_engine.dimensions.dimension_result import DimensionResult
from recommender_engine.dimensions.dimension_type_enum import DimensionTypeEnum
from recommender_engine.explanation.evidence_level import level_from_value
from recommender_engine.users import Users


class TrustScoreDimension(Dimension):
    HIGH = 0.75
    MEDIUM = 0.5

    def compute(self, users: Users) -> DimensionResult:
        trustor_attrs = users.getTrustor().getAttributes()
        trustee_attrs = users.getTrustee().getAttributes()
        common = [attr for attr in trustor_attrs
                  if trustor_attrs.get(attr) is not None and trustee_attrs.get(attr) is not None]
        if not common:
            value = None
        else:
            u = [trustor_attrs[a] for a in common]
            i = [trustee_attrs[a] for a in common]
            value = self._euclidean_similarity(u, i)
        level = level_from_value(value, self.HIGH, self.MEDIUM)
        reason = "vocês têm perfis de avaliação parecidos" if value is not None and value >= self.HIGH else None
        return DimensionResult(self.getType(), value, level, reason)

    @staticmethod
    def _euclidean_similarity(u: list[float], i: list[float]) -> float:
        d = math.sqrt(sum((u[k] - i[k]) ** 2 for k in range(len(u))))
        d_max = math.sqrt(len(u) * (4 ** 2))
        return 1 - (d / d_max)

    def getType(self) -> DimensionTypeEnum:
        return DimensionTypeEnum.TRUST_SCORE

