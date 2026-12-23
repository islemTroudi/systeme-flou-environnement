"""Historique des evaluations et export CSV."""
import logging
from datetime import datetime
from pathlib import Path

import pandas as pd

HISTORIQUE = Path("data/historique.csv")


def ligne_decision(scenario, valeurs, resultats, recommandation):
    ligne = {"date": datetime.now().isoformat(timespec="seconds"), "scenario": scenario}
    ligne.update(valeurs)
    for nom, r in resultats.items():
        ligne[nom] = None if r["valeur"] is None else round(r["valeur"], 1)
        ligne[f"niveau_{nom}"] = r["niveau"]
    ligne["recommandation"] = recommandation
    return ligne


def lire_historique(chemin=HISTORIQUE):
    return pd.read_csv(chemin) if chemin.exists() else pd.DataFrame()


def ajouter(ligne, chemin=HISTORIQUE):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    tableau = pd.concat([lire_historique(chemin), pd.DataFrame([ligne])], ignore_index=True)
    tableau.to_csv(chemin, index=False)
    logging.getLogger(__name__).info("Evaluation enregistree : %s", ligne["scenario"])