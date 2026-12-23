import json
import unittest
from pathlib import Path

from engine.moteur import CAS, NOMS, evaluer

CONFIG = Path(__file__).parent.parent / "config"


def niveaux(cas):
    resultats, _ = evaluer(dict(zip(NOMS, CAS[cas])), CONFIG)
    return resultats["risque"]["niveau"], resultats["priorite"]["niveau"]


class TestPrecaution(unittest.TestCase):
    def test_trois_cas(self):
        self.assertEqual(niveaux("favorable"), ("faible", "faible"))
        self.assertEqual(niveaux("moyen"), ("modere", "moyenne"))
        self.assertEqual(niveaux("degrade"), ("critique", "urgente"))

    def test_parametres_externes(self):
        parametres = json.loads((CONFIG / "inference.json").read_text(encoding="utf-8"))
        self.assertIn("precaution", parametres)


if __name__ == "__main__":
    unittest.main()
