"""Lance l'interface : python main.py  (ou : python -m streamlit run main.py)"""
import logging
import subprocess
import sys
from pathlib import Path

from streamlit.runtime import exists


def _interface():
    from ui.formulaire import afficher

    logging.basicConfig(filename="app.log", level=logging.INFO, encoding="utf-8",
                        format="%(asctime)s %(levelname)s %(name)s : %(message)s")
    afficher()


def _relancer_avec_streamlit():
    """Appele par "python main.py" : demarre le serveur Streamlit dans le dossier du projet."""
    script = Path(__file__).resolve()
    commande = [sys.executable, "-m", "streamlit", "run", str(script), "--server.address", "localhost"]
    try:
        return subprocess.call(commande, cwd=script.parent)
    except KeyboardInterrupt:
        return 0


if exists():
    _interface()
elif __name__ == "__main__":
    sys.exit(_relancer_avec_streamlit())
