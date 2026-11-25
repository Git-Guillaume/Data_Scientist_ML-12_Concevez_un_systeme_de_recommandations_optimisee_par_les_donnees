CONTEXTE = {"Area": "France", "Year": 2010, "Pesticide": 61903, "Temperature": 10.41, "Precipitation": 867}
REQUETE_PREDICT = {**CONTEXTE, "Item": "Maize"}
SOURCES = ["fourni", "partiel", "donnees_pays_annee", "moyenne_pays"]


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["model_loaded"] is True


def test_predict(client):
    response = client.post("/predict", json=REQUETE_PREDICT)
    assert response.status_code == 200
    data = response.json()
    assert data["Yield"] > 0
    assert data["source_climat"] == "fourni"
    assert data["climat_utilise"]["Avg_temp(c)"] == 10.41


def test_predict_climat_par_defaut(client):
    response = client.post("/predict", json={"Area": "France", "Item": "Maize", "Year": 2010})
    assert response.status_code == 200
    assert response.json()["source_climat"] == "donnees_pays_annee"


def test_predict_pays_inconnu(client):
    response = client.post("/predict", json={**REQUETE_PREDICT, "Area": "Frnace"})
    assert response.status_code == 422
    assert "France" in response.json()["detail"]


def test_predict_type_incorrect(client):
    response = client.post("/predict", json={**REQUETE_PREDICT, "Temperature": "Chaud"})
    assert response.status_code == 422


def test_predict_valeur_extreme(client):
    response = client.post("/predict", json={**REQUETE_PREDICT, "Temperature": -200})
    assert response.status_code == 422


def test_predict_annee_hors_periode(client):
    response = client.post("/predict", json={"Area": "France", "Item": "Maize", "Year": 2022})
    assert response.status_code == 200
    assert len(response.json()["avertissements"]) > 0


def test_recommend(client):
    response = client.post("/recommend", json=CONTEXTE)
    assert response.status_code == 200
    data = response.json()
    rendements = [r["Yield"] for r in data["classement"]]
    assert len(rendements) > 0
    assert rendements == sorted(rendements, reverse=True)
    assert data["source_climat"] in SOURCES


def test_recommend_type_incorrect(client):
    response = client.post("/recommend", json = {**CONTEXTE, "Precipitation":"Sécheresse"})
    assert response.status_code == 422


def test_recommend_valeur_extreme(client):
    response = client.post("/recommend", json={**CONTEXTE, "Temperature": 150})
    assert response.status_code == 422
    ...