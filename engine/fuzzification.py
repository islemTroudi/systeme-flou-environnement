"""Transforme les valeurs mesurees en degres d'appartenance."""
import math

import numpy as np
import skfuzzy as fuzz


class ErreurSaisie(ValueError):
    """Valeur manquante, non numerique ou hors plage."""


def valider_saisie(valeurs, entrees):
    for nom, v in entrees.items():
        if nom not in valeurs:
            raise ErreurSaisie(f"Valeur manquante : {nom}")
        x = valeurs[nom]
        if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
            raise ErreurSaisie(f"Valeur non numerique : {nom}")
        if not v["min"] <= x <= v["max"]:
            raise ErreurSaisie(f"{nom} = {x} hors plage [{v['min']}, {v['max']}]")


def fuzzifier(valeurs, entrees):
    """Retourne {variable: {label: degre entre 0 et 1}}."""
    valider_saisie(valeurs, entrees)
    resultat = {}
    for nom, v in entrees.items():
        x = np.array([valeurs[nom]], dtype=float)
        resultat[nom] = {
            label: float(getattr(fuzz, e["type"])(x, e["points"])[0])
            for label, e in v["ensembles"].items()
        }
    return resultat
