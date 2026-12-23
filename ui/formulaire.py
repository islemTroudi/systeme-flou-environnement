"""Saisie interactive : degres flous et regles en direct."""
from html import escape

import streamlit as st

from data_io.chargement import ErreurConfiguration, charger_configuration
from engine.evaluation import evaluer_regles
from engine.fuzzification import ErreurSaisie, fuzzifier
from engine.moteur import CAS, NOMS, evaluer
from ui.resultats import afficher_graphiques, afficher_historique, afficher_resultats, comparer
from ui.theme import accueil, aller, habiller, titre

ICONES = {"pollution_eau": "water_drop", "pollution_air": "air", "dechets": "delete", "temperature": "thermostat",
          "precipitations": "rainy", "humidite_sol": "humidity_percentage", "erosion": "landslide",
          "vegetation": "grass", "biodiversite": "pets", "disponibilite_eau": "water"}
SCENARIOS = {"Favorable": ("eco", CAS["favorable"]), "Modéré": ("balance", CAS["moyen"]),
             "Dégradé": ("warning", CAS["degrade"])}
COULEURS = {"faible": "#22c55e", "modere": "#eab308", "eleve": "#f97316", "critique": "#ef4444"}
def _barres(degres):
    return "".join(
        f'<div class="barre"><span>{escape(label)}</span><div><i style="width:{d * 100:.0f}%"></i></div>{d:.2f}</div>'
        for label, d in degres.items())


def _appliquer(valeurs):
    for nom, x in zip(NOMS, valeurs):
        st.session_state[nom] = float(x)


def _indicateurs(entrees, degres):
    titre("Les indicateurs")
    for colonne, (nom, (icone, valeurs)) in zip(st.columns(3), SCENARIOS.items()):
        colonne.button(nom, icon=f":material/{icone}:", on_click=_appliquer, args=(valeurs,), width="stretch")
    colonnes = st.columns(3)
    for i, (nom, v) in enumerate(entrees.items()):
        with colonnes[i % 3].container(border=True, key=f"carte_{nom}"):
            st.slider(f":material/{ICONES.get(nom, 'monitoring')}: {v['libelle']} ({v['unite']})",
                      float(v["min"]), float(v["max"]), step=float(v.get("pas", 1)), format="%.0f", key=nom)
            st.markdown(_barres(degres[nom]), unsafe_allow_html=True)
    gauche, droite, _ = st.columns([1.2, 1.2, 1.6])
    gauche.button("Voir les résultats", icon=":material/analytics:", type="primary", on_click=aller,
                  args=("resultats",), width="stretch")
    droite.button("Voir les règles activées", icon=":material/rule:", on_click=aller, args=("regles",),
                  width="stretch")


def _regles(activees):
    titre(f"Règles activées : {len(activees)}")
    if not activees:
        st.warning("Aucune règle activée : aucune décision possible.", icon=":material/info:")
    gauche, droite = st.columns(2)
    for i, a in enumerate(activees):
        risque = a["alors"].get("risque", "")
        (gauche if i % 2 == 0 else droite).markdown(
            f'<div class="regle" style="border-color:{COULEURS.get(risque, "#64748b")}">'
            f'<b>{escape(a["id"])}</b> · force {a["force"]:.2f} · risque <b>{escape(risque)}</b> · '
            f'priorité <b>{escape(a["alors"].get("priorite", "-"))}</b><br>'
            f'<small>{escape(a["justification"])}</small></div>', unsafe_allow_html=True)
    st.button("Modifier les indicateurs", icon=":material/arrow_back:", on_click=aller, args=("indicateurs",))


def _resultats(valeurs):
    with st.container(border=True, key="carte_resultats"):
        resultats, _ = evaluer(valeurs)
        scores, graphiques, comparaison, historique = st.tabs(
            [":material/speed: Scores", ":material/show_chart: Graphiques",
             ":material/compare_arrows: Comparaison", ":material/history: Historique"])
        with scores:
            afficher_resultats(resultats)
        with graphiques:
            afficher_graphiques(resultats)
        with comparaison:
            premier = st.selectbox("Premier scénario", list(CAS))
            comparer(premier)
        with historique:
            nom = next((c for c, v in CAS.items() if [valeurs[n] for n in NOMS] == v), "saisie manuelle")
            afficher_historique(nom, valeurs, resultats)
    gauche, droite, _ = st.columns([1.2, 1.2, 1.6])
    gauche.button("Modifier les valeurs", icon=":material/arrow_back:", on_click=aller,
                  args=("indicateurs",), width="stretch")
    droite.button("Expliquer par les règles", icon=":material/rule:", on_click=aller, args=("regles",),
                  width="stretch")


def afficher():
    st.set_page_config(page_title="EcoFlou", page_icon="static/logo_ecoflou.png", layout="wide")
    try:
        config = charger_configuration("config")
    except ErreurConfiguration as erreur:
        st.error(f"Configuration incorrecte : {erreur}")
        return
    entrees = config["entrees"]
    # Reaffecter les valeurs evite leur perte quand les curseurs ne sont pas affiches.
    for nom, v in entrees.items():
        st.session_state[nom] = st.session_state.get(nom, float(round((v["min"] + v["max"]) / 2)))
    page = st.session_state.setdefault("page", "accueil")
    habiller(page)

    valeurs = {nom: st.session_state[nom] for nom in entrees}
    try:
        degres = fuzzifier(valeurs, entrees)
    except ErreurSaisie as erreur:
        st.error(str(erreur))
        return
    activees = evaluer_regles(degres, config["regles"])
    # Conserve pour l'ecran des resultats (partie de Rania).
    st.session_state["valeurs"] = valeurs
    st.session_state["activees"] = activees

    if page == "indicateurs":
        _indicateurs(entrees, degres)
    elif page == "regles":
        _regles(activees)
    elif page == "resultats":
        _resultats(valeurs)
    else:
        accueil(len(entrees), len(config["regles"]))
