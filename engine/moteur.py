"""Assemble le moteur : saisie -> fuzzification -> regles -> sorties."""
import json
from pathlib import Path

from data_io.chargement import charger_configuration
from engine.evaluation import evaluer_regles
from engine.fuzzification import fuzzifier
from engine.inference import inferer


def evaluer(valeurs, dossier="config"):
    config = charger_configuration(dossier)
    params = json.loads((Path(dossier) / "inference.json").read_text(encoding="utf-8"))
    degres = fuzzifier(valeurs, config["entrees"])
    activees = evaluer_regles(degres, config["regles"])
    return inferer(activees, config["sorties"], params), activees


NOMS = ["pollution_eau", "pollution_air", "dechets", "temperature", "precipitations",
        "humidite_sol", "erosion", "vegetation", "biodiversite", "disponibilite_eau"]

CAS = {
    "favorable": [10, 10, 10, 20, 120, 75, 10, 85, 85, 85],
    "moyen":     [50, 50, 50, 28, 80, 50, 50, 50, 50, 50],
    "degrade":   [90, 85, 80, 40, 20, 10, 90, 10, 10, 10],
}

if __name__ == "__main__":
    for nom_cas, liste in CAS.items():
        resultats, activees = evaluer(dict(zip(NOMS, liste)))
        print(f"\n{nom_cas} ({len(activees)} regles activees)")
        for sortie, r in resultats.items():
            if r["valeur"] is None:
                print(f"  {sortie} : aucune regle")
            else:
                print(f"  {sortie} : {r['valeur']:.1f} ({r['niveau']})")