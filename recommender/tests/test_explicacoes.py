import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from incoming_data.collaboration import Collaboration
from incoming_data.demographic_data import DemographicData
from incoming_data.user import User
from recommender_engine.aggregation.weighted_average_aggregation import WeightedAverageAggregation
from recommender_engine.dimensions.affinity_dimension import AffinityDimension
from recommender_engine.dimensions.attribute_preference_dimension import AttributePreferenceDimension
from recommender_engine.dimensions.dimension_result import DimensionResult
from recommender_engine.dimensions.dimension_type_enum import DimensionTypeEnum
from recommender_engine.dimensions.friends_network_dimension import FriendsNetworkDimension
from recommender_engine.dimensions.trust_score_dimension import TrustScoreDimension
from recommender_engine.explanation.evidence_level import EvidenceLevel
from recommender_engine.explanation.explanation_builder import ExplanationBuilder
from recommender_engine.explanation.level_thresholds import LevelThresholds
from recommender_engine.explanation.recommendation_level import RecommendationLevel
from recommender_engine.recommender_system import RecommenderSystem
from recommender_engine.selection.all_dimensions_policy import AllDimensionsPolicy
from recommender_engine.users import Users
from recommender_engine.weight_config import WeightConfig

DEMO = DemographicData(city="Salvador", country="BR", age=0, course="Ciência da Computação")


def usuario(uid, amigos=(), atributos=None, interesses=("programação",), demo=DEMO):
    return User(user_id=uid, interests=list(interesses), demographic_data=demo,
                friends=list(amigos), attributes=dict(atributos or {}))


def colab(de, para, gostou, notas=None):
    return Collaboration(trustor_id=de, trustee_id=para, liked=gostou,
                         evaluation=notas or {"comunicação": 4}, timestamp="t")


class TestRedeDeAmigos(unittest.TestCase):
    def test_votos_mostra_fracao_sem_nomes(self):
        u = [usuario(1, amigos=[2, 3, 4]), usuario(2), usuario(3), usuario(4), usuario(9)]
        hist = [colab(2, 9, True), colab(3, 9, True), colab(4, 9, False)]
        e = FriendsNetworkDimension(u).compute(Users(u[0], u[4], hist))
        self.assertAlmostEqual(e.value, 2 / 3)
        self.assertEqual(e.level, EvidenceLevel.HIGH)
        self.assertIn("2 de 3 amigos", e.reason)

    def test_votos_com_um_amigo_nao_aparece(self):
        u = [usuario(1, amigos=[2]), usuario(2), usuario(9)]
        e = FriendsNetworkDimension(u).compute(Users(u[0], u[2], [colab(2, 9, True)]))
        self.assertEqual(e.value, 1.0)
        self.assertIsNone(e.reason)

    def test_sem_dados(self):
        u = [usuario(1, amigos=[2]), usuario(2), usuario(9)]
        e = FriendsNetworkDimension(u).compute(Users(u[0], u[2], []))
        self.assertIsNone(e.value)
        self.assertEqual(e.level, EvidenceLevel.NO_DATA)
        self.assertIsNone(e.reason)


class TestAtributosEAfinidade(unittest.TestCase):
    def test_atributos_por_faixa(self):
        alvo = usuario(9, atributos={"Comunicação": 4.5, "Ética": 3.5, "Reputação": 2.0})
        hist = [colab(k, 9, True, {"Comunicação": 5, "Ética": 3, "Reputação": 2}) for k in (2, 3)]
        dim = AttributePreferenceDimension(["Comunicação", "Ética", "Reputação"])
        e = dim.compute(Users(usuario(1), alvo, hist))
        self.assertIn("boas avaliações em comunicação", e.reason)
        self.assertIn("medianas em ética", e.reason)
        self.assertIn("não se destaca em reputação", e.reason)

    def test_atributo_com_uma_nota_nao_aparece(self):
        alvo = usuario(9, atributos={"Comunicação": 5.0})
        e = AttributePreferenceDimension(["Comunicação"]).compute(
            Users(usuario(1), alvo, [colab(2, 9, True, {"Comunicação": 5})]))
        self.assertEqual(e.value, 1.0)
        self.assertIsNone(e.reason)

    def test_afinidade_mostra_interesses_como_escritos(self):
        a = usuario(1, interesses=["Programação de jogos", "música"])
        b = usuario(2, interesses=["programador", "futebol"])
        e = AffinityDimension().compute(Users(a, b, []))
        self.assertIn("fazem o mesmo curso", e.reason)
        self.assertIn("moram na mesma cidade", e.reason)
        self.assertIn("Programação de jogos", e.reason)
        self.assertNotIn("BR", e.reason)

    def test_trust_score_ignora_atributo_none(self):
        a = usuario(1, atributos={"X": None, "Y": 4.0})
        b = usuario(2, atributos={"X": 3.0, "Y": 4.0})
        self.assertEqual(TrustScoreDimension().compute(Users(a, b, [])).value, 1.0)


class TestVeredito(unittest.TestCase):
    def exp(self, tipo, valor, nivel, motivo=None):
        return DimensionResult(tipo, valor, nivel, motivo)

    def test_cortes_fixos_em_tercos(self):
        c = LevelThresholds()
        self.assertEqual(c.level_for(0.33), RecommendationLevel.SLIGHTLY_RECOMMENDED)
        self.assertEqual(c.level_for(0.34), RecommendationLevel.RECOMMENDED)
        self.assertEqual(c.level_for(0.66), RecommendationLevel.RECOMMENDED)
        self.assertEqual(c.level_for(0.67), RecommendationLevel.HIGHLY_RECOMMENDED)
        self.assertEqual(len(RecommendationLevel), 3)

    def test_o_nivel_mais_baixo_e_pouco_recomendado(self):
        pesos = WeightConfig({DimensionTypeEnum.AFFINITY: 1.0, DimensionTypeEnum.FRIENDS_NETWORK: 1.0})
        r = ExplanationBuilder().build(None, 0.0, [
            self.exp(DimensionTypeEnum.AFFINITY, 0.0, EvidenceLevel.LOW, "vocês moram na mesma cidade"),
            self.exp(DimensionTypeEnum.FRIENDS_NETWORK, 0.0, EvidenceLevel.LOW)], pesos)
        self.assertEqual(r.level, RecommendationLevel.SLIGHTLY_RECOMMENDED)
        self.assertEqual(r.text, "Pouco recomendado. Vocês moram na mesma cidade.")
        self.assertNotIn("Não recomendado", r.text)

    def test_motivos_ordenados_limitados_e_sem_trust_score_nem_sem_dados(self):
        pesos = WeightConfig({t: 1.0 for t in DimensionTypeEnum})
        r = ExplanationBuilder(max_reasons=2).build(None, 0.7, [
            self.exp(DimensionTypeEnum.AFFINITY, 0.3, EvidenceLevel.LOW, "afinidade"),
            self.exp(DimensionTypeEnum.TRUST_SCORE, 1.0, EvidenceLevel.HIGH, "trust"),
            self.exp(DimensionTypeEnum.FRIENDS_NETWORK, 0.9, EvidenceLevel.HIGH, "amigos"),
            self.exp(DimensionTypeEnum.ATTRIBUTE_PREFERENCE, None, EvidenceLevel.NO_DATA, "nunca"),
        ], pesos)
        self.assertEqual([m.reason for m in r.reasons], ["amigos", "afinidade"])
        self.assertNotIn("trust", r.text)
        self.assertNotIn("nunca", r.text)


class TestSistema(unittest.TestCase):
    def test_escore_e_a_media_ponderada_dos_resultados_e_a_lista_vem_ordenada(self):
        u = [usuario(i, amigos=[j for j in range(1, 6) if j != i],
                     atributos={"comunicação": 3.0 + (i % 3) * 0.5}) for i in range(1, 6)]
        hist = [colab(i, j, (i + j) % 2 == 0, {"comunicação": 3 + (i + j) % 3})
                for i in range(1, 6) for j in range(1, 6) if i != j]
        dims = [AffinityDimension(), AttributePreferenceDimension(["comunicação"]),
                FriendsNetworkDimension(u), TrustScoreDimension()]
        pesos = WeightConfig({t: 0.25 for t in DimensionTypeEnum})
        rs = RecommenderSystem(WeightedAverageAggregation(), AllDimensionsPolicy(), dims, pesos,
                               u[0], u[1:], hist)
        recs = rs.recommend()
        self.assertEqual([r.score for r in recs], sorted((r.score for r in recs), reverse=True))
        for r in recs:
            valores = [d.compute(Users(u[0], r.candidate, hist)).value for d in dims]
            validos = [v for v in valores if v is not None]
            self.assertAlmostEqual(r.score, sum(validos) / len(validos))
            self.assertTrue(r.text.startswith(r.level.label))
            self.assertLessEqual(len(r.reasons), 3)

if __name__ == "__main__":
    unittest.main()

