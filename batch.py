"""Traitement batch : evalue chaque site d'un fichier CSV.

Usage : python batch.py data/sites_exemple.csv -o data/resultats.csv
"""
import argparse
import csv
import json
import logging
import sys
from pathlib import Path

from data_io.chargement import ErreurConfiguration, charger_configuration
from engine.evaluation import evaluer_regles
from engine.fuzzification import ErreurSaisie, fuzzifier
from engine.inference import inferer
from ui.resultats import recommandation

journal = logging.getLogger("batch")
CONFIG = Path(__file__).parent / "config"
COLONNES = ["site", "risque", "niveau_risque", "priorite", "niveau_priorite",
            "recommandation", "regles_activees", "erreur"]


def lire_sites(chemin, noms):
    """Lit le CSV (separateur ; ou ,) et verifie que les colonnes sont presentes."""
    with open(chemin, encoding="utf-8-sig", newline="") as fichier:
        entete = fichier.readline()
        fichier.seek(0)
        lecteur = csv.DictReader(fichier, delimiter=";" if ";" in entete else ",")
        absentes = [n for n in noms if n not in (lecteur.fieldnames or [])]
        if absentes:
            raise ValueError("Colonnes manquantes : " + ", ".join(absentes))
        return list(lecteur)


def _nombre(nom, texte):
    try:
        return float((texte or "").strip().replace(",", "."))
    except ValueError:
        raise ErreurSaisie(f"{nom} : valeur absente ou non numerique") from None


def traiter(lignes, config, parametres):
    """Retourne une ligne de resultat par site ; une erreur n'arrete pas le traitement."""
    sorties = []
    for numero, ligne in enumerate(lignes, start=1):
        resultat = dict.fromkeys(COLONNES, "")
        resultat["site"] = ligne.get("site") or f"ligne {numero}"
        try:
            valeurs = {nom: _nombre(nom, ligne[nom]) for nom in config["entrees"]}
            activees = evaluer_regles(fuzzifier(valeurs, config["entrees"]), config["regles"])
            scores = inferer(activees, config["sorties"], parametres)
            for sortie in ("risque", "priorite"):
                if scores[sortie]["valeur"] is not None:
                    resultat[sortie] = f"{scores[sortie]['valeur']:.1f}"
                    resultat[f"niveau_{sortie}"] = scores[sortie]["niveau"]
            resultat["recommandation"] = recommandation(scores["priorite"])
            resultat["regles_activees"] = " ".join(a["id"] for a in activees)
        except ErreurSaisie as erreur:
            resultat["erreur"] = str(erreur)
            journal.warning("%s : %s", resultat["site"], erreur)
        sorties.append(resultat)
    return sorties


def ecrire(chemin, resultats):
    # utf-8-sig et ; : ouverture directe dans Excel en francais.
    with open(chemin, "w", encoding="utf-8-sig", newline="") as fichier:
        ecrivain = csv.DictWriter(fichier, fieldnames=COLONNES, delimiter=";")
        ecrivain.writeheader()
        ecrivain.writerows(resultats)


def main(arguments=None):
    analyseur = argparse.ArgumentParser(description="Evaluation floue de plusieurs sites (CSV).")
    analyseur.add_argument("entree", help="fichier CSV des sites")
    analyseur.add_argument("-o", "--sortie", default="data/resultats.csv", help="CSV produit")
    options = analyseur.parse_args(arguments)
    logging.basicConfig(filename="app.log", level=logging.INFO, encoding="utf-8",
                        format="%(asctime)s %(levelname)s %(name)s : %(message)s")
    try:
        config = charger_configuration(CONFIG)
        parametres = json.loads((CONFIG / "inference.json").read_text(encoding="utf-8"))
        resultats = traiter(lire_sites(options.entree, config["entrees"]), config, parametres)
        ecrire(options.sortie, resultats)
    except (OSError, ValueError, ErreurConfiguration) as erreur:
        journal.error("%s", erreur)
        print(f"Erreur : {erreur}", file=sys.stderr)
        return 1
    erreurs = sum(1 for r in resultats if r["erreur"])
    journal.info("%d site(s) traite(s), %d en erreur", len(resultats), erreurs)
    print(f"{len(resultats)} site(s) traite(s), {erreurs} en erreur. Resultats : {options.sortie}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
