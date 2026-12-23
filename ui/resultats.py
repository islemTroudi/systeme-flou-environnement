"""Ecran des resultats et recommandations."""
import logging

import matplotlib.pyplot as plt
import streamlit as st

from data_io.chargement import charger_configuration
from data_io.export import ajouter, ligne_decision, lire_historique
from engine.moteur import CAS, NOMS, evaluer
from visualization.graphiques import graphique_sortie

RECOMMANDATIONS = {
    "faible": "Maintenir le suivi habituel de la zone.",
    "moyenne": "Renforcer la surveillance et identifier les sources de pression.",
    "elevee": "Planifier rapidement des actions de réduction et de restauration.",
    "urgente": "Intervenir immédiatement et alerter les responsables de la zone.",
}
NIVEAUX = {"modere": "modéré", "elevee": "élevée", "eleve": "élevé"}


def recommandation(priorite):
    """Texte associe au resultat de la sortie priorite."""
    if priorite["niveau"] is None:
        return "Aucune décision : aucune règle n'est activée."
    return RECOMMANDATIONS[priorite["niveau"]]


def afficher_resultats(resultats):
    st.subheader("Résultats")
    colonnes = st.columns(2)
    for colonne, nom, titre in zip(
        colonnes, ("risque", "priorite"), ("Risque écologique", "Priorité d'action")
    ):
        r = resultats[nom]
        with colonne:
            if r["valeur"] is None:
                st.metric(titre, "indisponible")
            else:
                st.metric(titre, f"{r['valeur']:.1f} / 100")
                st.progress(min(max(r["valeur"] / 100, 0.0), 1.0))
                st.write("Niveau : " + NIVEAUX.get(r["niveau"], r["niveau"]))
    st.info(recommandation(resultats["priorite"]))


def afficher_graphiques(resultats):
    sorties = charger_configuration("config")["sorties"]
    for nom, variable in sorties.items():
        figure = graphique_sortie(variable, resultats[nom])
        st.pyplot(figure)
        plt.close(figure)


def afficher_historique(scenario, valeurs, resultats):
    st.subheader("Historique")
    if st.button("Enregistrer cette évaluation"):
        texte = recommandation(resultats["priorite"])
        ajouter(ligne_decision(scenario, valeurs, resultats, texte))
    historique = lire_historique()
    if not historique.empty:
        st.dataframe(historique)
        st.download_button(
            "Exporter en CSV",
            historique.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
            "decisions.csv",
            "text/csv",
        )


def comparer(premier):
    st.subheader("Comparaison")
    second = st.selectbox("Comparer avec", [c for c in CAS if c != premier])
    lignes = {}
    for cas in (premier, second):
        resultats, _ = evaluer(dict(zip(NOMS, CAS[cas])))
        lignes[cas] = {
            nom: "-" if r["valeur"] is None else f"{r['valeur']:.1f} ({r['niveau']})"
            for nom, r in resultats.items()
        }
    st.table(lignes)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    st.title("Aide à la décision : zone humide")
    st.caption("Outil pédagogique, données d'exemple.")
    cas = st.selectbox("Scénario", list(CAS))
    valeurs = dict(zip(NOMS, CAS[cas]))
    resultats, _ = evaluer(valeurs)
    afficher_resultats(resultats)
    afficher_graphiques(resultats)
    comparer(cas)
    afficher_historique(cas, valeurs, resultats)