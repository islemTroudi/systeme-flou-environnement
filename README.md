# EcoFlou : aide à la décision environnementale (zone humide)

Mini-projet Fondements de l'IA (4 INFO). Binôme : Islem Troudi et Rania Miled.

Système flou de Mamdani : 10 entrées, 2 sorties (risque écologique, priorité d'action
avec recommandation), 30 règles.

## Installation (Python 3.10 ou plus)

Windows (PowerShell) :

    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt

Linux / macOS :

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt

## Lancer l'interface

    .venv\Scripts\python main.py

Puis ouvrir http://localhost:8501. Arrêt : Ctrl+C.
Sous Windows, on peut aussi double-cliquer sur `lancer.bat`.
Sous Linux / macOS : `.venv/bin/python main.py`.

## Traitement batch

    .venv\Scripts\python batch.py data\sites_exemple.csv -o data\resultats.csv

Le CSV d'entrée contient une colonne `site` et une colonne par indicateur
(séparateur `;` ou `,`). Le CSV produit contient les scores, les niveaux, la
recommandation, les règles activées et les erreurs de saisie.
`data/sites_200.csv` contient 200 sites fictifs.

## Tests

    .venv\Scripts\python -m unittest tests.test_moteur_islem tests.test_inference tests.test_batch

## Organisation

| Dossier | Rôle |
|---|---|
| `config/` | variables, règles et paramètres d'inférence (JSON) |
| `data_io/` | chargement et validation de la configuration |
| `engine/` | fuzzification, évaluation des règles, inférence |
| `ui/` | interface Streamlit |
| `visualization/` | courbes des fonctions d'appartenance |
| `data/` | jeux de données CSV |
| `tests/` | tests unitaires |

## Limites

Outil pédagogique : les seuils et les règles sont des hypothèses, il ne remplace
pas une étude environnementale. En cas d'erreur de lancement, vérifier que l'on
utilise bien le Python de `.venv`.
