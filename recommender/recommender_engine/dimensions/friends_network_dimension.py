from incoming_data.collaboration import Collaboration
from incoming_data.user import User
from recommender_engine.dimensions.dimension import Dimension
from recommender_engine.dimensions.dimension_result import DimensionResult
from recommender_engine.dimensions.dimension_type_enum import DimensionTypeEnum
from recommender_engine.explanation.evidence_level import EvidenceLevel, level_from_value
from recommender_engine.users import Users


class FriendsNetworkDimension(Dimension):
    MAX_DEPTH = 1
    HIGH = 2 / 3
    MEDIUM = 1 / 3
    MIN_FRIENDS_TO_SHOW = 2
    TEMPLATES = {
        EvidenceLevel.HIGH: "{k} de {n} amigos seus que já trabalharam com essa pessoa tiveram boa experiência",
        EvidenceLevel.MEDIUM: "as experiências dos seus amigos com essa pessoa foram mistas ({k} de {n} gostaram)",
        EvidenceLevel.LOW: "poucos amigos seus que já trabalharam com essa pessoa tiveram boa experiência ({k} de {n})",
    }

    def __init__(self, all_users: list[User]):
        self.user_lookup = {u.user_id: u for u in all_users}

    def compute(self, users: Users) -> DimensionResult:
        votes = self._votes(users)
        if not votes:
            return DimensionResult(self.getType(), None, EvidenceLevel.NO_DATA)
        k, n = sum(votes), len(votes)
        value = k / n
        level = level_from_value(value, self.HIGH, self.MEDIUM)
        reason = self.TEMPLATES[level].format(k=k, n=n) if n >= self.MIN_FRIENDS_TO_SHOW else None
        return DimensionResult(self.getType(), value, level, reason,
                               evidence={"friends_with_experience": n, "friends_who_liked": k})

    def _votes(self, users: Users) -> list[int]:
        trustor = users.getTrustor()
        trustee = users.getTrustee()
        collabs_by_trustor = self._index_by_trustor(users.getCollaborationHistory())
        return self._collect_votes(
            source_id=trustor.user_id,
            target_id=trustee.user_id,
            collabs_by_trustor=collabs_by_trustor,
            depth=1,
            visited={trustor.user_id},
        )

    def _direct_evaluation(self, source_id: int, target_id: int,
                           collabs_by_trustor: dict[int, list[Collaboration]]) -> int | None:
        collabs = [c for c in collabs_by_trustor.get(source_id, []) if c.trustee_id == target_id]
        if not collabs:
            return None
        mean_liked = sum(int(c.liked) for c in collabs) / len(collabs)
        return round(mean_liked)

    def _collect_votes(self, source_id: int, target_id: int,
                       collabs_by_trustor: dict[int, list[Collaboration]],
                       depth: int, visited: set[int]) -> list[int]:
        source = self.user_lookup.get(source_id)
        if source is None:
            return []
        votes: list[int] = []
        for friend_id in source.friends:
            if friend_id in visited or friend_id == target_id:
                continue
            direct = self._direct_evaluation(friend_id, target_id, collabs_by_trustor)
            if direct is not None:
                votes.append(direct)
                continue
            if depth < self.MAX_DEPTH:
                inner_votes = self._collect_votes(friend_id, target_id, collabs_by_trustor,
                                                  depth + 1, visited | {friend_id})
                if inner_votes:
                    votes.append(round(sum(inner_votes) / len(inner_votes)))
        return votes

    @staticmethod
    def _index_by_trustor(history: list[Collaboration]) -> dict[int, list[Collaboration]]:
        index: dict[int, list[Collaboration]] = {}
        for c in history:
            index.setdefault(c.trustor_id, []).append(c)
        return index

    def getType(self) -> DimensionTypeEnum:
        return DimensionTypeEnum.FRIENDS_NETWORK

