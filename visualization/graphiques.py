"""Courbes des sorties : ensembles, surface agregee et centre de gravite."""
import matplotlib.pyplot as plt
import skfuzzy as fuzz


def graphique_sortie(variable, resultat):
    x = resultat["x"]
    fig, ax = plt.subplots(figsize=(7, 3))
    for label, e in variable["ensembles"].items():
        fonction = {"trimf": fuzz.trimf, "trapmf": fuzz.trapmf}[e["type"]]
        ax.plot(x, fonction(x, e["points"]), "--", label=label)
    ax.fill_between(x, resultat["agregee"], alpha=0.5, label="agrégée")
    if resultat["valeur"] is not None:
        ax.axvline(resultat["valeur"], color="red", label="centre de gravité")
    ax.set_title(variable.get("libelle", ""))
    ax.legend(fontsize=7)
    fig.tight_layout()
    return fig