from recommender_engine.dimensions.dimension import Dimension
from recommender_engine.dimensions.dimension_result import DimensionResult
from recommender_engine.dimensions.dimension_type_enum import DimensionTypeEnum
from recommender_engine.explanation.evidence_level import level_from_value
from recommender_engine.explanation.text import join_pt
from recommender_engine.users import Users


class AttributePreferenceDimension(Dimension):
    HIGH = 0.75
    MEDIUM = 0.5
    MIN_RATINGS = 2

    def __init__(self, prioritized_attributes: list[str]):
        self.prioritized_attributes = prioritized_attributes

    def compute(self, users: Users) -> DimensionResult:
        trustee = users.getTrustee()
        trustee_attributes = trustee.getAttributes()
        values = [trustee_attributes[attr] for attr in self.prioritized_attributes
                  if trustee_attributes.get(attr) is not None]
        value = (sum(values) / len(values) - 1) / 4 if values else None
        level = level_from_value(value, self.HIGH, self.MEDIUM)
        if value is None:
            return DimensionResult(self.getType(), None, level)

        counts: dict[str, int] = {}
        for c in users.getCollaborationHistory():
            if c.trustee_id == trustee.user_id:
                for attr in c.evaluation:
                    counts[attr] = counts.get(attr, 0) + 1
        groups = {"high": [], "medium": [], "low": []}
        for attr in self.prioritized_attributes:
            mean = trustee_attributes.get(attr)
            if mean is None or counts.get(attr, 0) < self.MIN_RATINGS:
                continue
            key = "high" if mean >= 4 else ("medium" if mean >= 3 else "low")
            groups[key].append(attr.lower())
        parts = []
        if groups["high"]:
            parts.append(f"tem boas avaliações em {join_pt(groups['high'])}")
        if groups["medium"]:
            parts.append(f"tem avaliações medianas em {join_pt(groups['medium'])}")
        if groups["low"]:
            parts.append(f"ainda não se destaca em {join_pt(groups['low'])}")
        reason = f"{join_pt(parts)} (atributos que você priorizou)" if parts else None
        return DimensionResult(self.getType(), value, level, reason, evidence=groups)

    def getType(self) -> DimensionTypeEnum:
        return DimensionTypeEnum.ATTRIBUTE_PREFERENCE

