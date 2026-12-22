"""Ecran des resultats et recommandations."""
import streamlit as st

from engine.moteur import CAS, NOMS, evaluer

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


if __name__ == "__main__":
    st.title("Aide à la décision : zone humide")
    st.caption("Outil pédagogique, données d'exemple.")
    cas = st.selectbox("Scénario", list(CAS))
    resultats, _ = evaluer(dict(zip(NOMS, CAS[cas])))
    afficher_resultats(resultats)