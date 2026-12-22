import unittest

from engine.inference import inferer

PARAMS = {"implication": "min", "agregation": "max", "defuzzification": "centroid", "pas": 0.5}
SORTIES = {"priorite": {"min": 0, "max": 100, "ensembles": {
    "faible": {"type": "trimf", "points": [0, 20, 40]},
    "elevee": {"type": "trimf", "points": [60, 80, 100]},
}}}


def regle(label, force):
    return {"force": force, "alors": {"priorite": label}}


class TestInference(unittest.TestCase):
    def test_centre_d_un_triangle(self):
        res = inferer([regle("faible", 1.0)], SORTIES, PARAMS)["priorite"]
        self.assertAlmostEqual(res["valeur"], 20, places=1)
        self.assertEqual(res["niveau"], "faible")

    def test_implication_coupe_a_la_force(self):
        res = inferer([regle("elevee", 0.4)], SORTIES, PARAMS)["priorite"]
        self.assertAlmostEqual(res["agregee"].max(), 0.4)

    def test_agregation_de_deux_regles(self):
        res = inferer([regle("faible", 0.5), regle("elevee", 0.5)], SORTIES, PARAMS)["priorite"]
        self.assertAlmostEqual(res["valeur"], 50, places=1)

    def test_aucune_regle(self):
        res = inferer([], SORTIES, PARAMS)["priorite"]
        self.assertIsNone(res["valeur"])


if __name__ == "__main__":
    unittest.main()