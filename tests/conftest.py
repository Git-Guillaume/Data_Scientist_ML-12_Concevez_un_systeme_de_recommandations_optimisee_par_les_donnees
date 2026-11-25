import pandas as pd
import pytest
from fastapi.testclient import TestClient
from src.api import logger, model_loader
from src.api.main import app


@pytest.fixture
def reference(monkeypatch):
    """Mini table de référence, qui remplace celle chargée par l'API (tests unitaires de service.py)."""
    df = pd.DataFrame({
        "Area": ["France", "France", "France", "Angola"],
        "Item": ["Maize", "Maize", "Wheat", "Cassava"],
        "Year": [2009, 2010, 2010, 2010],
        "Pesticide(t)": [60000.0, 61903.0, 61903.0, 40.0],
        "Avg_temp(c)": [10.0, 10.41, 10.41, 24.79],
        "Avg_rainfall(mm/Y)": [867.0, 867.0, 867.0, 1010.0],
        "Yield(t/ha)": [8.5, 8.8, 7.0, 10.0]})
    monkeypatch.setattr(model_loader, "_reference", df)
    return df


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    """Client de test : démarre l'API (chargement du modèle) et écrit les logs dans un dossier temporaire."""
    logger.LOG_PATH = tmp_path_factory.mktemp("logs") / "predictions.jsonl"
    with TestClient(app) as c:
        yield c