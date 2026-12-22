"""Lance l'interface : streamlit run main.py"""
import logging

from ui.formulaire import afficher

logging.basicConfig(filename="app.log", level=logging.INFO, encoding="utf-8",
                    format="%(asctime)s %(levelname)s %(name)s : %(message)s")
afficher()
