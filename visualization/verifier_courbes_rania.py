"""Trace les courbes des variables de Rania et cherche les trous."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import skfuzzy as fuzz

config = json.loads(Path("config/variables_rania.json").read_text(encoding="utf-8"))
dossier = Path("docs/courbes")
dossier.mkdir(parents=True, exist_ok=True)

for groupe in ("entrees", "sorties"):
    for nom, var in config[groupe].items():
        x = np.arange(var["min"], var["max"] + var["pas"], var["pas"], dtype=float)
        couverture = np.zeros_like(x)
        plt.figure(figsize=(7, 3))
        for label, ens in var["ensembles"].items():
            fonction = {"trimf": fuzz.trimf, "trapmf": fuzz.trapmf}[ens["type"]]
            y = fonction(x, ens["points"])
            couverture = np.maximum(couverture, y)
            plt.plot(x, y, label=label)
        plt.title(var["libelle"])
        plt.xlabel(var["unite"])
        plt.legend()
        plt.tight_layout()
        plt.savefig(dossier / f"{nom}.png")
        plt.close()
        trous = x[couverture == 0]
        print(f"{nom} : {'OK' if trous.size == 0 else f'TROU vers {trous[0]}'}")