import csv
import tempfile
import unittest
from pathlib import Path

import batch

EXEMPLE = Path(__file__).parent.parent / "data" / "sites_exemple.csv"


class TestBatch(unittest.TestCase):
    def setUp(self):
        self.dossier = tempfile.TemporaryDirectory()
        self.sortie = Path(self.dossier.name) / "resultats.csv"

    def tearDown(self):
        self.dossier.cleanup()

    def _lire(self):
        with open(self.sortie, encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f, delimiter=";"))

    def test_fichier_exemple(self):
        self.assertEqual(batch.main([str(EXEMPLE), "-o", str(self.sortie)]), 0)
        lignes = self._lire()
        self.assertEqual(len(lignes), 5)
        self.assertLess(float(lignes[0]["risque"]), float(lignes[2]["risque"]))
        self.assertIn("hors plage", lignes[4]["erreur"])
        self.assertEqual(lignes[4]["risque"], "")

    def test_colonnes_manquantes(self):
        entree = Path(self.dossier.name) / "faux.csv"
        entree.write_text("site;pollution_eau\nA;10\n", encoding="utf-8")
        self.assertEqual(batch.main([str(entree), "-o", str(self.sortie)]), 1)
        self.assertFalse(self.sortie.exists())


if __name__ == "__main__":
    unittest.main()
