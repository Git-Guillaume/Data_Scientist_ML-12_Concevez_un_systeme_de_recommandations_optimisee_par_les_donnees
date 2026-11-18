from urllib import response

from fastapi.testclient import TestClient
from src.api.main import app

# Données de test
VALID_CONTEXT = {
    "Area":"France",
    "Year":2010,
    "Pesticide": 61903,
    "Temperature": 10.41,
    "Precipitation": 867
}


with TestClient(app) as context:


    def test_health():
        """Test de l'endpoint Health."""
        assert response.status_code == 200
        data = response.json()
        assert data["model_loaded"] == True


    def test_predict():
        """Test de l'endpoint POST/predict."""
        response = context.post("/predict", json=VALID_CONTEXT)
        assert response.status_code == 200
        data = response.json()
        assert data["Yield"] > 0
        assert data["source_donne"] in ["fourni", "partiel", "donnees_pays", "moyenne_pays"]
        assert data["climat_utilise"] is not None


    def test_predict_invalid_data():
        """Test de comportement de l'endpoint POST/predict face à des valeurs incorrectes."""
        response = context.post("/predict", json={"Temperature": "Chaud"})
        assert response.status_code == 422


    def test_predict_extreme_values():
        """Test de comportement de l'endpoint POST/predict face à des valeurs abérrantes."""
        response = context.post("/predict", json={"Temperature": -200})
        assert response.status_code == 422


    def test_recommend():
        """Test de l'endpoint POST/recommend."""
        response = context.post("/recommend", json=VALID_CONTEXT)
        assert response.status_code == 200
        data = response.json()
        assert data["Yield"] > 0
        assert data["source_donne"] in ["fourni", "partiel", "donnees_pays", "moyenne_pays"]
        assert data["climat_utilise"] is not None


    def test_recommend_invalid_data():
        """Test de comportement de l'endpoint POST/recommend face à des valeurs incorrectes."""
        response = context.post("/predict", json={"Precipitation": "Sécheresse" })
        assert response.status_code == 422


    def test_recommend_extreme_values():
        """Test de comportement de l'endpoint POST/recommend face à des valeurs abérrantes."""
        response = context.post("/predict", json={"Temperature": 150})
        assert response.status_code == 422

