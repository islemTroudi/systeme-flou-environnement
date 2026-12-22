"""Calcule la force d'activation des regles (ET = min, OU = max)."""
import logging

journal = logging.getLogger(__name__)
OPERATEURS = {"ET": min, "OU": max}


def evaluer_regles(degres, regles):
    """Retourne les regles activees, de la plus forte a la plus faible."""
    activees = []
    for regle in regles:
        force = OPERATEURS[regle["operateur"]](degres[v][l] for v, l in regle["si"])
        if force > 0:
            activees.append({"id": regle["id"], "force": force,
                             "alors": regle["alors"],
                             "justification": regle.get("justification", "")})
    journal.info("%d regle(s) activee(s) sur %d", len(activees), len(regles))
    return sorted(activees, key=lambda a: a["force"], reverse=True)
