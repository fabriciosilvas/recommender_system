from incoming_data.collaboration import Collaboration
from incoming_data.user import User
from incoming_data.demographic_data import DemographicData
from recommender_engine.aggregation.weighted_average_aggregation import WeightedAverageAggregation
from recommender_engine.dimensions.affinity_dimension import AffinityDimension
from recommender_engine.dimensions.attribute_preference_dimension import AttributePreferenceDimension
from recommender_engine.dimensions.dimension_type_enum import DimensionTypeEnum
from recommender_engine.dimensions.friends_network_dimension import FriendsNetworkDimension
from recommender_engine.dimensions.trust_score_dimension import TrustScoreDimension
from recommender_engine.recommender_system import RecommenderSystem
from recommender_engine.selection.all_dimensions_policy import AllDimensionsPolicy
from recommender_engine.weight_config import WeightConfig
import random

ARCHETYPES = {
    1: {
        "communication": 4,
        "technical_skill": 3,
        "reliability": 4,
    },
    2: {
        "communication": 2,
        "technical_skill": 5,
        "reliability": 4,
    },
    3: {
        "communication": 5,
        "technical_skill": 3,
        "reliability": 5,
    },
    4: {
        "communication": 4,
        "technical_skill": 4,
        "reliability": 4,
    },
    5: {
        "communication": 2,
        "technical_skill": 3,
        "reliability": 2,
    },
    6: {
        "communication": 5,
        "technical_skill": 3,
        "reliability": 1,
    }
}

def generate_evaluation(rated_archetype: dict[str, int], rng: random.Random) -> dict[str, int]:
    evaluation = {}
    for attribute, true_value in rated_archetype.items():
        noise = rng.randint(-1, 1)
        noisy_value = true_value + noise
        evaluation[attribute] = max(1, min(5, noisy_value))
    return evaluation

def liked_from_evaluation(evaluation: dict[str, int]) -> bool:
    mean = sum(evaluation.values()) / len(evaluation)
    return mean >= 3

def generate_collaborations(
    groups: list[list[int]],
    archetypes: dict[int, dict[str, int]],
    seed: int = 42,
    timestamp: str = "2026-05-01T10:00:00Z",
) -> list[Collaboration]:
    rng = random.Random(seed)
    collaborations = []

    for group in groups:
        for trustor_id in group:
            for trustee_id in group:
                if trustor_id == trustee_id:
                    continue
                evaluation = generate_evaluation(archetypes[trustee_id], rng)
                liked = liked_from_evaluation(evaluation)
                collaborations.append(Collaboration(
                    trustor_id=trustor_id,
                    trustee_id=trustee_id,
                    liked=liked,
                    evaluation=evaluation,
                    timestamp=timestamp,
                ))

    return collaborations

def compute_user_attributes(
    collaborations: list[Collaboration],
    all_attributes: list[str],
) -> dict[int, dict[str, float | None]]:
    sums: dict[int, dict[str, float]] = {}
    counts: dict[int, dict[str, int]] = {}

    for c in collaborations:
        sums.setdefault(c.trustee_id, {})
        counts.setdefault(c.trustee_id, {})
        for attr, value in c.evaluation.items():
            sums[c.trustee_id][attr] = sums[c.trustee_id].get(attr, 0) + value
            counts[c.trustee_id][attr] = counts[c.trustee_id].get(attr, 0) + 1

    result: dict[int, dict[str, float | None]] = {}
    for user_id in sums:
        result[user_id] = {}
        for attr in all_attributes:
            if attr in sums[user_id] and counts[user_id][attr] > 0:
                result[user_id][attr] = sums[user_id][attr] / counts[user_id][attr]
            else:
                result[user_id][attr] = None

    return result

def compute_friendships(collaborations: list[Collaboration]) -> dict[int, list[int]]:
    liked_pairs: set[tuple[int, int]] = set()
    for c in collaborations:
        if c.liked:
            liked_pairs.add((c.trustor_id, c.trustee_id))

    friends: dict[int, list[int]] = {}
    for (a, b) in liked_pairs:
        if (b, a) in liked_pairs:
            friends.setdefault(a, []).append(b)

    return {uid: sorted(set(fs)) for uid, fs in friends.items()}

username = ["", "alice", "bob", "carol", "david", "maria", "helena"]

GROUPS = [
    [1, 2, 3],
    [4, 5, 6],
]
ALL_ATTRIBUTES = ["communication", "technical_skill", "reliability"]

collaborations = generate_collaborations(GROUPS, ARCHETYPES, seed=42)

for c in collaborations:
    print(c)

attributes_by_user = compute_user_attributes(collaborations, ALL_ATTRIBUTES)

friends = compute_friendships(collaborations)

alice = User(
    user_id=1,
    interests=["programação", "livros"],
    demographic_data=DemographicData(
        city="Salvador", country="BR", age=22, course="Ciência da Computação"
    ),
    friends=[],
    attributes={}
)

bob = User(
    user_id=2,
    interests=["programação", "livros"],
    demographic_data=DemographicData(
        city="Salvador", country="BR", age=23, course="Ciência da Computação"
    ),
    friends=[],
    attributes={}
)

carol = User(
    user_id=3,
    interests=["programação", "livros"],
    demographic_data=DemographicData(
        city="Recife", country="BR", age=24, course="Biologia"
    ),
    friends=[],
    attributes={}
)

david = User(
    user_id=4,
    interests=["música", "esportes"],
    demographic_data=DemographicData(
        city="Salvador", country="BR", age=25, course="Ciência da Computação"
    ),
    friends=[],
    attributes={}
)

maria = User(
    user_id=5,
    interests=["culinária", "fotografia"],
    demographic_data=DemographicData(
        city="Buenos Aires", country="AR", age=28, course="Filosofia"
    ),
    friends=[],
    attributes={}
)

helena = User(
    user_id=6,
    interests=["culinária", "livros"],
    demographic_data=DemographicData(
        city="Fortaleza", country="BR", age=28, course="Gastronomia"
    ),
    friends=[],
    attributes={}
)

candidates = [bob, carol, david, maria, helena]
all_users = [alice] + candidates

for user in all_users:
    user.attributes = attributes_by_user.get(user.user_id, {
        attr: None for attr in ALL_ATTRIBUTES
    })
    user.friends = friends.get(user.user_id, [])

dimensions = [
    AffinityDimension(),
    AttributePreferenceDimension(prioritized_attributes=["communication"]),
    FriendsNetworkDimension(all_users=all_users),
    TrustScoreDimension(),
]

weights = WeightConfig({
    DimensionTypeEnum.AFFINITY: 0.25,
    DimensionTypeEnum.ATTRIBUTE_PREFERENCE: 0.25,
    DimensionTypeEnum.FRIENDS_NETWORK: 0.25,
    DimensionTypeEnum.TRUST_SCORE: 0.25,
})

recommender = RecommenderSystem(
    aggregation=WeightedAverageAggregation(),
    dimension_selector=AllDimensionsPolicy(),
    dimensions=dimensions,
    weights=weights,
    trustor=alice,
    candidates=candidates,
    collaboration_history=collaborations,
)

scores = recommender.recommend()

for i in scores:
    print(i)

