"""Chargement et validation des fichiers JSON du dossier config."""
import json
from pathlib import Path

# Utilise tant que variables_rania.json n'est pas present.
SORTIES_EN_ATTENTE = {"priorite": ["faible", "moyenne", "elevee", "urgente"]}
TAILLES = {"trimf": 3, "trapmf": 4}


class ErreurConfiguration(ValueError):
    """Fichier de configuration incorrect."""


def _lire(chemin):
    try:
        return json.loads(chemin.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as erreur:
        raise ErreurConfiguration(f"{chemin.name} : {erreur}") from erreur


def _verifier_variable(nom, v):
    if not v.get("ensembles") or v.get("min", 0) >= v.get("max", 0):
        raise ErreurConfiguration(f"{nom} : bornes ou ensembles incorrects")
    for label, e in v["ensembles"].items():
        points = e.get("points", [])
        if len(points) != TAILLES.get(e.get("type")) or points != sorted(points):
            raise ErreurConfiguration(f"{nom}.{label} : type ou points incorrects")


def _verifier_regle(regle, entrees, labels_sorties):
    rid = regle.get("id", "?")
    if regle.get("operateur") not in ("ET", "OU"):
        raise ErreurConfiguration(f"{rid} : operateur doit etre ET ou OU")
    if not regle.get("si") or not regle.get("alors"):
        raise ErreurConfiguration(f"{rid} : partie 'si' ou 'alors' vide")
    for variable, label in regle["si"]:
        if label not in entrees.get(variable, {}).get("ensembles", {}):
            raise ErreurConfiguration(f"{rid} : condition inconnue {variable}={label}")
    for sortie, label in regle["alors"].items():
        if label not in labels_sorties.get(sortie, []):
            raise ErreurConfiguration(f"{rid} : consequence inconnue {sortie}={label}")


def charger_configuration(dossier="config"):
    """Fusionne variables_*.json et regles_*.json."""
    dossier = Path(dossier)
    entrees, sorties, regles = {}, {}, []
    for chemin in sorted(dossier.glob("variables_*.json")):
        contenu = _lire(chemin)
        for cible, cle in ((entrees, "entrees"), (sorties, "sorties")):
            for nom, v in contenu.get(cle, {}).items():
                if nom in cible:
                    raise ErreurConfiguration(f"Variable definie deux fois : {nom}")
                _verifier_variable(nom, v)
                cible[nom] = v
    labels = dict(SORTIES_EN_ATTENTE)
    labels.update({nom: list(v["ensembles"]) for nom, v in sorties.items()})
    identifiants = set()
    for chemin in sorted(dossier.glob("regles_*.json")):
        for regle in _lire(chemin).get("regles", []):
            _verifier_regle(regle, entrees, labels)
            if regle["id"] in identifiants:
                raise ErreurConfiguration(f"Regle en double : {regle['id']}")
            identifiants.add(regle["id"])
            regles.append(regle)
    if not entrees or not regles:
        raise ErreurConfiguration(f"Aucune variable ou regle dans {dossier}")
    return {"entrees": entrees, "sorties": sorties, "regles": regles}
