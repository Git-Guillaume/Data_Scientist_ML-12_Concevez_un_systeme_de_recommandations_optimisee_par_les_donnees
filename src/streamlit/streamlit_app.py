import os
import requests
import streamlit as st
import pandas as pd

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="Aide à la décision agricole", layout="wide")


@st.cache_data(ttl=3600)
def charger_options():
    """Pays, cultures par pays et période des données (renvoyés par l'API)."""
    r = requests.get(f"{API_URL}/options", timeout=10)
    r.raise_for_status()
    return r.json()


@st.cache_data(ttl=3600)
def charger_climat(pays: str, annee: int):
    """Valeurs de climat par défaut pour un pays et une année."""
    r = requests.get(f"{API_URL}/climat", params={"Area": pays, "Year": annee}, timeout=10)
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
        return None, detail if isinstance(detail, str) else "Entrée invalide : vérifiez les champs."
    return None, f"Erreur de l'API (code {r.status_code})."


st.title("Aide à la décision agricole")

try:
    options = charger_options()
except requests.exceptions.RequestException:
    st.error(f"Impossible de joindre l'API ({API_URL}). Vérifiez qu'elle est lancée.")
    st.stop()

an_min, an_max = options["annees"]["min"], options["annees"]["max"]

# Menu latéral
mode = st.sidebar.radio("Mode", ["Prédiction", "Recommandation"])
pays = st.sidebar.selectbox("Pays", sorted(options["cultures_par_pays"]))
annee = st.sidebar.number_input("Année", min_value=an_min, max_value=2030, value=an_max, step=1)

culture = None
if mode == "Prédiction":
    culture = st.sidebar.selectbox("Culture",options["cultures_par_pays"][pays])

avec_climat = st.sidebar.checkbox("Renseigner le climat de ma parcelle")
climat = {}
if avec_climat:
    defaut = charger_climat(pays, int(annee))
    climat["Pesticide"] = st.sidebar.number_input(
        "Pesticides (tonnes)", min_value=0.0, value=float(defaut["Pesticide(t)"]),
        key=f"pest_{pays}_{annee}")
    climat["Temperature"] = st.sidebar.slider(
        "Température moyenne (°C)", -20.0, 40.0, float(defaut["Avg_temp(c)"]),
        key=f"temp_{pays}_{annee}")
    climat["Precipitation"] = st.sidebar.slider(
        "Précipitation (mm)", 0.0, max(4000.0, float(defaut["Avg_rainfall(mm/Y)"])),
        float(defaut["Avg_rainfall(mm/Y)"]),
        key=f"precip_{pays}_{annee}")

lancer = st.sidebar.button("Lancer")

# Requête API
payload = {"Area": pays, "Year": int(annee), **climat}
if mode == "Prédiction":
    payload["Item"] = culture

if lancer:
    if mode == "Prédiction":
        data, erreur = appeler_api("/predict", payload)
        if erreur:
            st.error(erreur)
        else:
            st.metric("Rendement prédit", f"{data['Yield']:.2f} t/ha")
            for message in data["avertissements"]:
                st.warning(message)
            with st.expander("Climat utilisé pour la prédiction"):
                st.write(data["source_climat"])
                st.table(data["climat_utilise"])
    else:
        data, erreur = appeler_api("/recommend", payload)
        if erreur:
            st.error(erreur)
        else:
            tableau = pd.DataFrame(data["classement"])
            st.subheader(f"Cultures classées pour {pays} en {int(annee)}")
            st.bar_chart(tableau, x="Item", y="Yield", sort="-Yield",
                         x_label="Culture", y_label="Rendement prédit (t/ha)", color="#2E7D32")
            st.dataframe(tableau, hide_index=True)
            for message in data["avertissements"]:
                st.warning(message)
            st.info("Classement par rendement prédit (t/ha). Les cultures à fort rendement en tonnes "
                    "(pomme de terre, manioc…) arrivent souvent en tête sans être pour autant plus rentables.")