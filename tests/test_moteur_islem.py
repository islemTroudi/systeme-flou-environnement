import unittest
from pathlib import Path

from data_io.chargement import charger_configuration
from engine.evaluation import evaluer_regles
from engine.fuzzification import ErreurSaisie, fuzzifier

CONFIG = charger_configuration(Path(__file__).parent.parent / "config")
# Valeurs par defaut pour les variables non etudiees dans un test (dont celles de Rania).
BASE = {nom: (v["min"] + v["max"]) / 2 for nom, v in CONFIG["entrees"].items()}
FAVORABLE = {**BASE, "pollution_eau": 10, "pollution_air": 10, "dechets": 10,
             "temperature": 20, "precipitations": 90}


class TestMoteur(unittest.TestCase):
    def test_degres(self):
        d = fuzzifier({**FAVORABLE, "pollution_eau": 35}, CONFIG["entrees"])
        self.assertAlmostEqual(d["pollution_eau"]["faible"], 0.4)
        self.assertAlmostEqual(d["pollution_eau"]["moyenne"], 0.4)
        self.assertEqual(d["pollution_eau"]["elevee"], 0)

    def test_saisies_refusees(self):
        for mauvaise in (150, -1, "abc", None, float("nan")):
            with self.assertRaises(ErreurSaisie):
                fuzzifier({**FAVORABLE, "pollution_eau": mauvaise}, CONFIG["entrees"])
        with self.assertRaises(ErreurSaisie):
            fuzzifier({}, CONFIG["entrees"])

    def test_et_ou(self):
        degres = {"a": {"x": 0.2}, "b": {"x": 0.7}}
        regles = [{"id": i, "operateur": op, "si": [["a", "x"], ["b", "x"]], "alors": {}}
                  for i, op in (("E", "ET"), ("O", "OU"))]
        forces = {a["id"]: a["force"] for a in evaluer_regles(degres, regles)}
        self.assertEqual(forces, {"E": 0.2, "O": 0.7})

    def test_cas_favorable(self):
        activees = evaluer_regles(fuzzifier(FAVORABLE, CONFIG["entrees"]), CONFIG["regles"])
        ids = {a["id"] for a in activees}
        self.assertTrue({"R01", "R14"} <= ids)
        self.assertNotIn("R03", ids)


if __name__ == "__main__":
    unittest.main()
