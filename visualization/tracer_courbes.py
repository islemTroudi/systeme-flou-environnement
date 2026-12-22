"""Trace les fonctions d'appartenance et verifie qu'il n'y a aucun trou."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import skfuzzy as fuzz

source = Path(sys.argv[1])
config = json.loads(source.read_text(encoding="utf-8"))
variables = {**config.get("entrees", {}), **config.get("sorties", {})}

fig, axes = plt.subplots(len(variables), 1, figsize=(8, 2.6 * len(variables)), squeeze=False)
for ax, (nom, v) in zip(axes[:, 0], variables.items()):
    x = np.linspace(v["min"], v["max"], 1001)
    degres = []
    for label, e in v["ensembles"].items():
        y = getattr(fuzz, e["type"])(x, e["points"])
        degres.append(y)
        ax.plot(x, y, label=label)
    couverture = np.max(degres, axis=0).min()
    print(f"{nom}: degre minimal {couverture:.2f}", "OK" if couverture > 0 else "TROU")
    ax.set_title(f"{v['libelle']} ({v['unite']})")
    ax.legend(loc="upper right", fontsize=8)

fig.tight_layout()
sortie = Path("docs") / f"courbes_{source.stem}.png"
sortie.parent.mkdir(exist_ok=True)
fig.savefig(sortie, dpi=110)
print("Image :", sortie)
