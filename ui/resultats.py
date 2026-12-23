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


def afficher_scores(resultats):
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
            historique.to_csv(index=False).encode("utf-8-sig"),
            "decisions.csv",
            "text/csv",
        )


def comparer(valeurs):
    st.subheader("Comparaison")
    second = st.selectbox("Comparer la saisie avec", list(CAS))
    lignes = {}
    for cas, v in (("saisie", valeurs), (second, dict(zip(NOMS, CAS[second])))):
        resultats, _ = evaluer(v)
        lignes[cas] = {
            nom: "-" if r["valeur"] is None else f"{r['valeur']:.1f} ({r['niveau']})"
            for nom, r in resultats.items()
        }
    st.table(lignes)


def afficher_resultats(resultats):
    """Page complete : scores, courbes, comparaison et historique."""
    afficher_scores(resultats)
    valeurs = st.session_state.get("valeurs")
    if valeurs:
        afficher_graphiques(resultats)
        comparer(valeurs)
        afficher_historique("saisie", valeurs, resultats)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    st.title("Aide à la décision : zone humide")
    st.caption("Outil pédagogique, données d'exemple.")
    cas = st.selectbox("Scénario", list(CAS))
    st.session_state["valeurs"] = dict(zip(NOMS, CAS[cas]))
    resultats, _ = evaluer(st.session_state["valeurs"])
    afficher_resultats(resultats)