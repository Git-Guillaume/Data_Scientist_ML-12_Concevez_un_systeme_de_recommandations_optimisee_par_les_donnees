import pandas as pd
import pytest

from src.api import model_loader


@pytest.fixture
def reference(monkeypatch):
    """Mini table de référence, qui remplace celle chargée par l'API."""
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