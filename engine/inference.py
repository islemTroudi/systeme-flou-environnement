"""Inference de Mamdani : implication min, agregation max, centre de gravite."""
import numpy as np
import skfuzzy as fuzz


def inferer(activees, sorties, parametres):
    """Calcule chaque sortie a partir des regles activees.

    Retourne {nom: {"valeur", "niveau", "x", "agregee"}}.
    valeur et niveau valent None si aucune regle n'agit sur la sortie.
    """
    attendu = {"implication": "min", "agregation": "max"}
    for cle, valeur in attendu.items():
        if parametres[cle] != valeur:
            raise ValueError(f"{cle} : seule la methode '{valeur}' est geree")

    resultats = {}
    pas = parametres["pas"]
    for nom, var in sorties.items():
        x = np.arange(var["min"], var["max"] + pas, pas, dtype=float)
        ensembles = {
            label: {"trimf": fuzz.trimf, "trapmf": fuzz.trapmf}[e["type"]](x, e["points"])
            for label, e in var["ensembles"].items()
        }
        agregee = np.zeros_like(x)
        for regle in activees:
            if nom in regle["alors"]:
                coupe = np.fmin(regle["force"], ensembles[regle["alors"][nom]])
                agregee = np.fmax(agregee, coupe)

        valeur = niveau = None
        if agregee.any():
            valeur = float(fuzz.defuzz(x, agregee, parametres["defuzzification"]))
            niveau = max(ensembles, key=lambda l: np.interp(valeur, x, ensembles[l]))
        resultats[nom] = {"valeur": valeur, "niveau": niveau, "x": x, "agregee": agregee}
    return resultats