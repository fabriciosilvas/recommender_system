import functools
import math
import re

from nltk.corpus import stopwords
from nltk.stem import RSLPStemmer

from recommender_engine.dimensions.dimension import Dimension
from recommender_engine.dimensions.dimension_result import DimensionResult
from recommender_engine.dimensions.dimension_type_enum import DimensionTypeEnum
from recommender_engine.explanation.evidence_level import level_from_value
from recommender_engine.explanation.text import join_pt
from recommender_engine.users import Users


class AffinityDimension(Dimension):
    HIGH = 2 / 3
    MEDIUM = 1 / 3
    MAX_INTERESTS = 2

    def __init__(self, weight_interests: float = 0.5, weight_demographic: float = 0.5, age_sigma: float = 0.0):
        self.w_interests = weight_interests
        self.w_demographic = weight_demographic
        self.age_sigma = age_sigma
        self._stemmer = RSLPStemmer()
        self._stem = functools.lru_cache(maxsize=None)(self._stemmer.stem)
        self._stopwords = set(stopwords.words("portuguese"))

    def compute(self, users: Users) -> DimensionResult:
        trustor, trustee = users.getTrustor(), users.getTrustee()
        value = self._score(trustor, trustee)
        level = level_from_value(value, self.HIGH, self.MEDIUM)
        if value is None:
            return DimensionResult(self.getType(), None, level)

        facts = []
        demo_u, demo_v = trustor.demographic_data, trustee.demographic_data
        same_course = bool(demo_u and demo_v and demo_u.course == demo_v.course)
        same_city = bool(demo_u and demo_v and demo_u.country == demo_v.country and demo_u.city == demo_v.city)
        if same_course:
            facts.append("fazem o mesmo curso")
        if same_city:
            facts.append("moram na mesma cidade")
        trustee_texts = {i.strip().casefold() for i in trustee.interests}
        exact = [i for i in trustor.interests if i.strip().casefold() in trustee_texts][: self.MAX_INTERESTS]
        common = self._tokenize_interests(trustor.interests) & self._tokenize_interests(trustee.interests)
        similar = [i for i in trustor.interests if i not in exact and self._tokens(i) & common]
        if exact:
            facts.append(f"compartilham o interesse por {join_pt(exact)}")
        elif similar:
            facts.append(f"têm interesses parecidos, como {join_pt(similar[: self.MAX_INTERESTS])}")
        shared = exact or similar[: self.MAX_INTERESTS]
        reason = f"vocês {join_pt(facts)}" if facts else None
        return DimensionResult(self.getType(), value, level, reason,
                               evidence={"same_course": same_course, "same_city": same_city,
                                         "shared_interests": shared})


    def _score(self, trustor, trustee) -> float | None:
        sim_interests = self._interest_similarity(trustor, trustee)
        sim_demographic = self._demographic_similarity(trustor, trustee)
        if sim_interests is None and sim_demographic is None:
            return None
        if sim_interests is None:
            return sim_demographic
        if sim_demographic is None:
            return sim_interests
        return self.w_interests * sim_interests + self.w_demographic * sim_demographic

    def _interest_similarity(self, trustor, trustee) -> float | None:
        tokens_u = self._tokenize_interests(trustor.interests)
        tokens_v = self._tokenize_interests(trustee.interests)
        if not tokens_u and not tokens_v:
            return None
        if not tokens_u or not tokens_v:
            return 0.0
        return len(tokens_u & tokens_v) / len(tokens_u | tokens_v)

    def _tokens(self, interest: str) -> set[str]:
        words = re.findall(r"[a-záàâãéêíóôõúüç]+", interest.lower())
        return {self._stem(w) for w in words if w not in self._stopwords}

    def _tokenize_interests(self, interests: list[str]) -> set[str]:
        tokens = set()
        for interest in interests:
            tokens |= self._tokens(interest)
        return tokens

    def _demographic_similarity(self, trustor, trustee) -> float | None:
        demo_u = trustor.demographic_data
        demo_v = trustee.demographic_data
        if demo_u is None or demo_v is None:
            return None
        sim_country = 1.0 if demo_u.country == demo_v.country else 0.0
        sim_city = 1.0 if demo_u.country == demo_v.country and demo_u.city == demo_v.city else 0.0
        sim_course = 1.0 if demo_u.course == demo_v.course else 0.0
        return (sim_country + sim_city + sim_course) / 3

    def _age_similarity(self, age_u: int, age_v: int) -> float:
        diff = abs(age_u - age_v)
        return math.exp(-(diff ** 2) / (2 * self.age_sigma ** 2))

    def getType(self) -> DimensionTypeEnum:
        return DimensionTypeEnum.AFFINITY

