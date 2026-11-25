import os

import requests
import streamlit as st
import pandas as pd


# ============================================================
# CONFIGURATION
# ============================================================

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="AgriDecision | Aide à la décision agricole",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# IDENTITÉ VISUELLE
# ============================================================

st.markdown(
    """
    <style>
    :root {
        --agri-green: #236B45;
        --agri-green-dark: #173F2D;
        --agri-green-light: #EAF3ED;
        --agri-sage: #DCE9DF;
        --agri-text: #20352A;
        --agri-muted: #718078;
        --agri-border: #E2E9E4;
        --agri-background: #F7F9F7;
    }

    .stApp {
        background: var(--agri-background);
        color: var(--agri-text);
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 1180px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }

    /* En-tête */
    .brand {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 2.2rem;
    }

    .brand-icon {
        display: flex;
        align-items: center;
        justify-content: center;
        width: 44px;
        height: 44px;
        border-radius: 13px;
        background: var(--agri-green-light);
        font-size: 25px;
    }

    .brand-name {
        color: var(--agri-green-dark);
        font-size: 1.2rem;
        font-weight: 750;
        letter-spacing: -0.4px;
    }

    .brand-caption {
        color: var(--agri-muted);
        font-size: 0.76rem;
        margin-top: 2px;
    }

    .status-pill {
        margin-left: auto;
        padding: 6px 11px;
        border-radius: 20px;
        background: #E6F3E9;
        color: #267344;
        font-size: 0.76rem;
        font-weight: 650;
    }

    /* Titre principal */
    .hero {
        margin-bottom: 1.7rem;
    }

    .hero h1 {
        color: var(--agri-green-dark);
        font-size: clamp(2rem, 4vw, 2.8rem);
        font-weight: 750;
        letter-spacing: -1.5px;
        margin-bottom: 0.45rem;
    }

    .hero p {
        color: var(--agri-muted);
        font-size: 1.02rem;
        margin: 0;
    }

    .section-heading {
        color: var(--agri-green-dark);
        font-size: 1.12rem;
        font-weight: 700;
        margin: 0 0 0.25rem 0;
    }

    .section-caption {
        color: var(--agri-muted);
        font-size: 0.86rem;
        margin-bottom: 1rem;
    }

    /* Cartes de navigation */
    div[data-testid="stRadio"] > div {
        gap: 0.8rem;
    }

    div[data-testid="stRadio"] label {
        background: white;
        border: 1px solid var(--agri-border);
        border-radius: 14px;
        padding: 0.9rem 1.1rem;
        min-height: 62px;
    }

    div[data-testid="stRadio"] label:has(input:checked) {
        background: var(--agri-green-light);
        border-color: var(--agri-green);
    }

    div[data-testid="stRadio"] label p {
        font-weight: 650;
        color: var(--agri-text);
    }

    /* Conteneurs et formulaires */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-color: var(--agri-border);
        border-radius: 16px;
        background: white;
    }

    div[data-testid="stWidgetLabel"] p {
        color: #40564A;
        font-size: 0.88rem;
        font-weight: 600;
    }

    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div {
        border-radius: 9px;
        border-color: var(--agri-border);
    }

    div[data-testid="stSlider"] [data-baseweb="slider"] {
        padding-top: 0.4rem;
    }

    /* Boutons */
    .stButton > button {
        width: 100%;
        min-height: 48px;
        border-radius: 10px;
        border: 1px solid var(--agri-green);
        background: var(--agri-green);
        color: white;
        font-weight: 700;
        transition: background 0.2s ease, transform 0.2s ease;
    }

    .stButton > button:hover {
        background: var(--agri-green-dark);
        border-color: var(--agri-green-dark);
        color: white;
        transform: translateY(-1px);
    }

    /* Indicateurs */
    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid var(--agri-border);
        border-radius: 14px;
        padding: 1.1rem 1.25rem;
    }

    div[data-testid="stMetricLabel"] {
        color: var(--agri-muted);
    }

    div[data-testid="stMetricValue"] {
        color: var(--agri-green-dark);
        font-weight: 750;
    }

    /* Alertes */
    div[data-testid="stAlert"] {
        border-radius: 11px;
    }

    /* Tableaux */
    div[data-testid="stDataFrame"] {
        border: 1px solid var(--agri-border);
        border-radius: 12px;
        overflow: hidden;
    }

    /* Pied de page */
    .footer {
        color: var(--agri-muted);
        font-size: 0.78rem;
        text-align: center;
        padding-top: 2rem;
        margin-top: 2rem;
        border-top: 1px solid var(--agri-border);
    }

    @media (max-width: 700px) {
        [data-testid="stMainBlockContainer"] {
            padding: 1.2rem 1rem 3rem;
        }

        .hero h1 {
            font-size: 2rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# FONCTIONS API — LOGIQUE CONSERVÉE
# ============================================================

@st.cache_data(ttl=3600)
def charger_options():
    """Pays, cultures par pays et période des données (renvoyés par l'API)."""
    r = requests.get(f"{API_URL}/options", timeout=10)
    r.raise_for_status()
    return r.json()


@st.cache_data(ttl=3600)
def charger_climat(pays: str, annee: int):
    """Valeurs de climat par défaut pour un pays et une année."""
    r = requests.get(
        f"{API_URL}/climat",
        params={"Area": pays, "Year": annee},
        timeout=10,
    )
    r.raise_for_status()
    return r.json()["climat"]


def appeler_api(route: str, payload: dict):
    """Envoie la requête à l'API. Renvoie (données, message d'erreur)."""
    try:
        r = requests.post(f"{API_URL}{route}", json=payload, timeout=30)
    except requests.exceptions.RequestException:
        return None, f"Impossible de joindre l'API ({API_URL})."

    if r.status_code == 200:
        return r.json(), None

    if r.status_code == 422:
        detail = r.json().get("detail", "Entrée invalide.")
        return (
            None,
            detail if isinstance(detail, str)
            else "Entrée invalide : vérifiez les champs.",
        )

    return None, f"Erreur de l'API (code {r.status_code})."


# ============================================================
# EN-TÊTE
# ============================================================

st.markdown(
    """
    <div class="brand">
        <div class="brand-icon">🌱</div>
        <div>
            <div class="brand-name">AgriDecision</div>
            <div class="brand-caption">Agriculture · Données · Décision</div>
        </div>
        <div class="status-pill">● Espace d'analyse</div>
    </div>

    <div class="hero">
        <h1>Aide à la décision agricole</h1>
        <p>
            Analysez le potentiel agricole et identifiez les cultures
            adaptées à votre environnement.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# CHARGEMENT DES OPTIONS
# ============================================================

try:
    options = charger_options()
except requests.exceptions.RequestException:
    st.error(
        f"Impossible de joindre l'API ({API_URL}). "
        "Vérifiez qu'elle est lancée."
    )
    st.stop()

an_min, an_max = options["annees"]["min"], options["annees"]["max"]


# ============================================================
# NAVIGATION ET PARAMÈTRES
# ============================================================

st.markdown(
    '<div class="section-heading">Choisissez votre analyse</div>',
    unsafe_allow_html=True,
)

mode = st.radio(
    "Type d'analyse",
    ["Prédiction", "Recommandation"],
    horizontal=True,
    label_visibility="collapsed",
)

st.markdown(
    """
    <div class="section-heading">Configuration de l'analyse</div>
    <div class="section-caption">
        Renseignez les informations géographiques et agricoles.
    </div>
    """,
    unsafe_allow_html=True,
)

with st.container(border=True):
    col_pays, col_annee = st.columns(2)

    with col_pays:
        pays = st.selectbox(
            "Pays",
            sorted(options["cultures_par_pays"]),
        )

    with col_annee:
        annee = st.number_input(
            "Année",
            min_value=an_min,
            max_value=2030,
            value=an_max,
            step=1,
        )

    culture = None
    if mode == "Prédiction":
        culture = st.selectbox(
            "Culture à analyser",
            options["cultures_par_pays"][pays],
        )

    st.markdown("---")

    st.markdown(
        """
        <div class="section-heading">Données climatiques</div>
        <div class="section-caption">
            Utilisez les valeurs par défaut ou personnalisez les
            paramètres selon les conditions de votre parcelle.
        </div>
        """,
        unsafe_allow_html=True,
    )

    avec_climat = st.checkbox("Personnaliser les données climatiques")

    climat = {}

    if avec_climat:
        try:
            defaut = charger_climat(pays, int(annee))
        except requests.exceptions.RequestException:
            st.error(
                "Impossible de récupérer les données climatiques. "
                "Vérifiez la disponibilité de l'API."
            )
            st.stop()

        col_climat_1, col_climat_2 = st.columns(2)

        with col_climat_1:
            climat["Pesticide"] = st.number_input(
                "Pesticides (tonnes)",
                min_value=0.0,
                value=float(defaut["Pesticide(t)"]),
                key=f"pest_{pays}_{annee}",
            )

            climat["Temperature"] = st.slider(
                "Température moyenne (°C)",
                -20.0,
                40.0,
                float(defaut["Avg_temp(c)"]),
                key=f"temp_{pays}_{annee}",
            )

        with col_climat_2:
            climat["Precipitation"] = st.slider(
                "Précipitations (mm)",
                0.0,
                max(4000.0, float(defaut["Avg_rainfall(mm/Y)"])),
                float(defaut["Avg_rainfall(mm/Y)"]),
                key=f"precip_{pays}_{annee}",
            )

    else:
        st.caption(
            "Les données climatiques par défaut de l'API seront utilisées."
        )


# ============================================================
# EXÉCUTION
# ============================================================

st.markdown("")

col_action, col_info = st.columns([1, 2])

with col_action:
    lancer = st.button("🌱  Lancer l'analyse", type="primary")

with col_info:
    st.caption(
        "Les résultats seront calculés à partir des paramètres sélectionnés."
    )


# Payload API — structure conservée
payload = {"Area": pays, "Year": int(annee), **climat}

if mode == "Prédiction":
    payload["Item"] = culture


# ============================================================
# RÉSULTATS
# ============================================================

if lancer:
    route = "/predict" if mode == "Prédiction" else "/recommend"

    with st.spinner("Analyse des données agricoles en cours..."):
        data, erreur = appeler_api(route, payload)

    if erreur:
        st.error(erreur)

    elif mode == "Prédiction":
        st.markdown("---")

        st.markdown(
            """
            <div class="section-heading">Résultat de la prédiction</div>
            <div class="section-caption">
                Estimation du rendement pour les paramètres sélectionnés.
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_resultat, col_culture = st.columns(2)

        with col_resultat:
            st.metric(
                "Rendement prédit",
                f"{data['Yield']:.2f} t/ha",
            )

        with col_culture:
            st.metric("Culture analysée", culture)

        if data["avertissements"]:
            st.markdown("#### Points de vigilance")
            for message in data["avertissements"]:
                st.warning(message)

        with st.expander("Détails des données climatiques utilisées"):
            st.write(data["source_climat"])
            st.table(data["climat_utilise"])

    else:
        st.markdown("---")

        st.markdown(
            f"""
            <div class="section-heading">
                Classement des cultures
            </div>
            <div class="section-caption">
                Cultures classées pour {pays} en {int(annee)}.
            </div>
            """,
            unsafe_allow_html=True,
        )

        tableau = pd.DataFrame(data["classement"])

        if not tableau.empty:
            classement = tableau.sort_values(
                by="Yield",
                ascending=False,
            ).reset_index(drop=True)

            col_top_1, col_top_2, col_top_3 = st.columns(3)

            for col, position in zip(
                [col_top_1, col_top_2, col_top_3],
                range(min(3, len(classement))),
            ):
                ligne = classement.iloc[position]
                with col:
                    st.metric(
                        f"#{position + 1} · {ligne['Item']}",
                        f"{ligne['Yield']:.2f} t/ha",
                    )

            st.markdown("#### Comparaison des rendements")

            st.bar_chart(
                classement,
                x="Item",
                y="Yield",
                sort="-Yield",
                x_label="Culture",
                y_label="Rendement prédit (t/ha)",
                color="#2E7D32",
            )

            with st.expander("Consulter le classement détaillé", expanded=True):
                st.dataframe(
                    classement,
                    hide_index=True,
                    use_container_width=True,
                )

        else:
            st.info("Aucune culture n'a été retournée pour cette analyse.")

        if data["avertissements"]:
            st.markdown("#### Points de vigilance")
            for message in data["avertissements"]:
                st.warning(message)

        st.info(
            "Le classement repose sur le rendement prédit (t/ha). "
            "Les cultures à fort rendement en tonnes (pomme de terre, "
            "manioc…) arrivent souvent en tête sans être pour autant "
            "plus rentables."
        )


# ============================================================
# PIED DE PAGE
# ============================================================

st.markdown(
    """
    <div class="footer">
        AgriDecision · Outil d'aide à la décision agricole
    </div>
    """,
    unsafe_allow_html=True,
)
