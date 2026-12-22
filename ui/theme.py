"""Habillage du site : video de fond, barre haute, menu lateral et banniere."""
import json
from pathlib import Path
from urllib.parse import quote

import streamlit as st

STATIC = Path(__file__).parent.parent / "static"
LOGO = "app/static/logo_ecoflou.png"
PAGES = [("accueil", "home", "Accueil"), ("indicateurs", "tune", "Indicateurs"),
         ("regles", "rule", "Règles activées"),
         ("resultats", "analytics", "Résultats")]

STYLE = """<style>
/* Menu lateral aligne a gauche */
[data-testid="stSidebar"] .stButton button{justify-content:flex-start;padding:12px 16px}
[data-testid="stSidebar"] .stButton button div,[data-testid="stSidebar"] .stButton button>span{justify-content:flex-start;text-align:left}
[data-testid="stSidebar"] .stButton button>div{width:100%}
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@300;500;800&display=swap');
html,body,.stApp,.stApp p,.stApp h1,.stApp h2,.stApp h3{font-family:'Montserrat',sans-serif}
body{background:linear-gradient(160deg,#1d5c4a,#0b2a1c 55%,#06170f) fixed}
.stApp,[data-testid="stHeader"]{background:transparent}
#fond-video,#fond-voile{position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none}
#fond-video{object-fit:cover;z-index:-2}
#fond-voile{z-index:-1;background:linear-gradient(90deg,rgba(4,24,14,.82),rgba(4,24,14,.45) 60%,rgba(4,24,14,.6))}
.block-container{padding-top:3.5rem;max-width:1180px}
[data-testid="stSidebar"]{background:rgba(8,42,26,.66);backdrop-filter:blur(14px);border-right:1px solid #ffffff1f}
.marque{display:flex;align-items:center;gap:12px;font-weight:800;font-size:1.35rem;color:#fff;white-space:nowrap}
.marque img{width:64px;height:64px;object-fit:contain}
[data-testid="stSidebar"] .marque{margin-bottom:14px}
.equipe{margin-top:30px;color:#cfe8d8;font-size:.82rem}
.st-key-entete{background:rgba(7,36,22,.62);backdrop-filter:blur(12px);border-radius:16px;padding:10px 16px}
[data-testid="stSidebar"] .stButton button{justify-content:flex-start;border-radius:10px;border-color:transparent;background:transparent}
.symbole{font-family:'Material Symbols Rounded';font-weight:400;font-style:normal;font-size:2rem;line-height:1;-webkit-font-feature-settings:'liga';font-feature-settings:'liga';color:#a9e66b}
.atout span.symbole{font-size:2rem;color:#a9e66b}
.st-key-entete [data-testid="stMarkdownContainer"]{margin-bottom:0}
.hero{padding:52px 6px 30px;text-shadow:0 2px 18px #0009}
.hero .t1{font-size:clamp(3rem,8vw,6rem);font-weight:800;line-height:1;color:#fff;letter-spacing:.03em}
.hero .t2{font-size:clamp(2.2rem,6vw,4.4rem);font-weight:300;line-height:1.15;color:#fff;letter-spacing:.08em}
.trait{width:340px;max-width:70%;height:6px;border-radius:6px;background:linear-gradient(90deg,#8bd346,#2f8a55);margin:14px 0 28px}
.atout{display:flex;gap:18px;align-items:center;margin-bottom:18px;max-width:600px}
.atout i{flex:0 0 62px;height:62px;border-radius:50%;background:#1f6b4299;display:grid;place-items:center}
.atout b{font-size:1.2rem;color:#fff}.atout span{display:block;color:#e3f2e8;font-size:.9rem}
[class*="st-key-carte_"]{background:rgba(7,36,22,.68);backdrop-filter:blur(12px);
 border-radius:16px;border-color:#ffffff26;transition:border-color .2s}
[class*="st-key-carte_"]:hover{border-color:#8bd346}
.stButton button{background:rgba(7,36,22,.72);border-radius:40px;border:1px solid #8bd346;color:#fff}
.stButton button:hover,[data-testid="stSidebar"] .stButton button:hover{background:linear-gradient(90deg,#7cc243,#2f8a55);color:#fff}
.stButton button[kind="primary"],[data-testid="stSidebar"] .stButton button[kind="primary"]{background:linear-gradient(90deg,#5fa82f,#2f8a55);border-color:#8bd346}
.barre{display:flex;align-items:center;gap:8px;font-size:.78rem;margin:2px 0}
.barre span{width:75px}.barre div{flex:1;height:7px;border-radius:9px;background:#ffffff24}
.barre i{display:block;height:100%;border-radius:9px;background:linear-gradient(90deg,#8bd346,#34d399);transition:width .4s}
.regle{border-left:6px solid;border-radius:12px;background:rgba(7,36,22,.8);backdrop-filter:blur(10px);padding:10px 14px;margin-bottom:8px}
.regle small{color:#c4dccd}
.titre-page{margin-top:18px}
</style>"""


def _fond_video():
    videos = sorted(p for p in STATIC.glob("*") if p.suffix.lower() in (".mp4", ".webm"))
    if not videos:
        return
    url = json.dumps("app/static/" + quote(videos[0].name))
    st.html(f"""<script>
if (!document.getElementById("fond-video")) {{
  const v = document.createElement("video");
  v.id = "fond-video"; v.src = {url};
  v.muted = v.loop = v.playsInline = true;
  v.autoplay = !matchMedia("(prefers-reduced-motion: reduce)").matches;
  const voile = document.createElement("div"); voile.id = "fond-voile";
  document.body.prepend(v, voile);
  if (v.autoplay) v.play().catch(() => {{}});
}}
</script>""", unsafe_allow_javascript=True)


def aller(page):
    st.session_state["page"] = page


def _atout(icone, titre, texte):
    st.markdown(f'<div class="atout"><i><span class="symbole">{icone}</span></i>'
                f'<div><b>{titre}</b><span>{texte}</span></div></div>', unsafe_allow_html=True)


def _menu(prefixe, zones, page):
    """Un bouton par page ; la page affichee est mise en evidence."""
    for zone, (nom, icone, libelle) in zip(zones, PAGES):
        zone.button(libelle, key=f"{prefixe}_{nom}", icon=f":material/{icone}:", on_click=aller,
                    args=(nom,), type="primary" if nom == page else "secondary", width="stretch")


def habiller(page):
    """Affiche le decor commun : fond, menu lateral et en-tete."""
    st.markdown(STYLE, unsafe_allow_html=True)
    _fond_video()
    marque = f'<div class="marque"><img src="{LOGO}" alt="Logo EcoFlou">EcoFlou</div>'
    with st.sidebar:
        st.markdown(marque, unsafe_allow_html=True)
        _menu("cote", [st] * len(PAGES), page)
        st.markdown('<div class="equipe">Islem Troudi et Rania Miled</div>', unsafe_allow_html=True)
    with st.container(key="entete"):
        colonnes = st.columns([1.6, 1, 1.1, 1.3, 1.1], vertical_alignment="center")
        colonnes[0].markdown(marque, unsafe_allow_html=True)
        _menu("haut", colonnes[1:], page)


def accueil(nb_indicateurs, nb_regles):
    st.markdown('<div class="hero"><div class="t1">ZONE</div><div class="t2">HUMIDE</div>'
                '<div class="trait"></div></div>', unsafe_allow_html=True)
    _atout("eco", "Observer le milieu", f"{nb_indicateurs} indicateurs à ajuster, avec leurs degrés flous en direct.")
    _atout("balance", "Comprendre la décision", f"{nb_regles} règles de Mamdani, chacune avec sa force et sa justification.")
    gauche, droite, _ = st.columns([1.2, 1.2, 1.6])
    gauche.button("Évaluer le milieu", icon=":material/tune:", type="primary", on_click=aller,
                  args=("indicateurs",), width="stretch")
    droite.button("Voir les règles", icon=":material/rule:", on_click=aller, args=("regles",), width="stretch")


def titre(texte):
    st.markdown(f'<h3 class="titre-page">{texte}</h3>', unsafe_allow_html=True)
