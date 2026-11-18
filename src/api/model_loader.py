import os
import joblib
import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
MODEL_PATH = Path(os.getenv("MODEL_PATH", BASE_DIR / "models" / "rf.joblib"))
DATA_PATH = Path(os.getenv("DATA_PATH", BASE_DIR / "data" / "02_traitee" / "CYP_yield_merged.csv"))

# Variables globales
_model = None
_reference = None


def chargement_modele():
    """Charge le modèle et la table de référence en mémoire (appelé au démarrage de l'API)."""
    global _model, _reference
    _model = joblib.load(MODEL_PATH)
    _reference = pd.read_csv(DATA_PATH)


def get_model():
    """Sert le modèle."""
    if _model is None:
        raise RuntimeError("Modèle non chargé.")
    return _model


def get_reference():
    """Sert le fichier de référence"""
    if _reference is None:
        raise RuntimeError("Référence non chargée.")
    return _reference


def modele_charge() -> bool:
    """Indication si modèle chargé."""
    if _model is not None:
        return True
