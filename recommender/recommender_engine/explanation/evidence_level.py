from enum import Enum


class EvidenceLevel(Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    NO_DATA = "no_data"


def level_from_value(value: float | None, high: float, medium: float) -> EvidenceLevel:
    if value is None:
        return EvidenceLevel.NO_DATA
    if value >= high:
        return EvidenceLevel.HIGH
    if value >= medium:
        return EvidenceLevel.MEDIUM
    return EvidenceLevel.LOW

