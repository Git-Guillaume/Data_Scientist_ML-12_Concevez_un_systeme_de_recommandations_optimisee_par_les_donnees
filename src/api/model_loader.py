import joblib
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Variables globales
_racine = Path("..").resolve()
_model = None
_pipeline = None
_features = None
_config = None

def download_model():
    """Télécharge le model depuis l'image Docker."""
    global _model, _pipeline, _features, _config
    RF = joblib.load(_racine / "rf.joblib")
    _model = RF

def get_model():
    if _model is None:
        raise Exception("Modèle non chargé.")
    return _model

def get_pipeline():
    if _pipeline is None:
        raise Exception("Pipeline non chargé.")
    return _pipeline

def get_features():
    if _features is None:
        raise Exception(" Features non chargées.")
    return _features

def get_config():
    if _config is None:
        raise Exception("Configuration non chargée.")
    return _config

