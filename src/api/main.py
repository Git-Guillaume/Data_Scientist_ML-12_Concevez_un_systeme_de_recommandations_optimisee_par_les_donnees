import time
import pandas as pd
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from src.api.schemas import CultureFeatures, HealthResponse ,YieldPredict, ItemRecommendation
from src.api.model_loader import download_model, get_model, get_features,get_config, get_pipeline
from src.api.logger import init_logger, log_prediction

# Lifespan - Chargement du modèle au démarrage de l'API
@asynccontextmanager
async def lifespan(app: FastAPI):
    download_model()
    init_logger()
    yield


app = FastAPI(
    title="Système de recommandation des cultures",
    description="Prédiction des rendements de cultures selon caractéristique et recommandation des cultures depuis les données agronomiques renseignées.",
    version="1.0.0",
    lifespan=lifespan
)

# Endpoint Check Health
@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(
        status="ok",
        model_loaded=True)


# Endpoint prédiction du rendement
@app.get("/predict", response_model=YieldPredict)
def predict(culture: CultureFeatures):
    start = time.time()
    try:
        X = pd.DataFrame([culture.model_dump()])
        yield_predict = float(get_model().predict(X)[0])
        latency_ms = (time.time() - start) * 1000
        log_prediction(_yield= yield_predict, latency_ms = latency_ms)
        return YieldPredict(Yield = yield_predict)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Endpoint recommendation selon données agronomiques
@app.get("/item", response_model=ItemRecommendation)
def recommend(culture: CultureFeatures):
    start = time.time()
    try:
        X = pd.DataFrame([culture.model_dump()])
        return ItemRecommendation(
            Item = X["Item"],
            Yield = X["Yield"].sort_values(ascending=False).head(10))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



