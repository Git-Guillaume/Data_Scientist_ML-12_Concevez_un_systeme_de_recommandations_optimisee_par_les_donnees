"""Interface Streamlit : interroge l'API, sans aucune logique de machine learning."""
import os

import requests
import streamlit as st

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


st.title("Aide à la décision agricole")

try:
    options = charger_options()
except requests.exceptions.RequestException:
    st.error(f"Impossible de joindre l'API ({API_URL}). Vérifiez qu'elle est lancée.")
    st.stop()

an_min, an_max = options["annees"]["min"], options["annees"]["max"]

# --- Menu latéral ---
mode = st.sidebar.radio("Mode", ["Prédiction", "Recommandation"])
pays = st.sidebar.selectbox("Pays", sorted(options["cultures_par_pays"]))
annee = st.sidebar.number_input("Année", min_value=1990, max_value=2030)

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
        "Précipitation (mm)", 0.0, 4000.0, float(defaut["Avg_rainfall(mm/Y)"]),
        key=f"precip_{pays}_{annee}")

lancer = st.sidebar.button("Lancer")

# --- Requête (affichée pour l'instant, envoyée à l'étape suivante) ---
payload = {"Area": pays, "Year": int(annee), **climat}
if mode == "Prédiction":
    payload["Item"] = culture

if lancer:
    st.write("Requête qui sera envoyée à l'API :")
    st.json(payload)