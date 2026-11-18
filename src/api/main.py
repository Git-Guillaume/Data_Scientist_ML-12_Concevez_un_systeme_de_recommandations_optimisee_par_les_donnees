import time
import pandas as pd
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from src.api.schemas import HealthResponse, PredictRequest, YieldPredict, RecommendRequest, RecommendResponse, ItemRecommendation, OptionsResponse, ClimatResponse
from src.api.model_loader import chargement_modele, get_model, get_reference, modele_charge
from src.api.logger import init_logger, log_prediction
from src.api.service import trouver_nom, completer_climat,construire_ligne, avertissements, avertissement_annee

# Lifespan - Chargement du modèle au démarrage de l'API
@asynccontextmanager
async def lifespan(app: FastAPI):
    chargement_modele()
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
        model_loaded=modele_charge())


# Endpoint prédiction du rendement
@app.post("/predict", response_model=YieldPredict, summary="Prediction de culture", description="Permet d'obtenir une prédiction de rendement selon les caractéristiques fournies. ")
def predict(req : PredictRequest):
    debut = time.time()
    ref = get_reference()

    try:
        area = trouver_nom(req.Area, ref["Area"].unique(),"Pays")
        item = trouver_nom(req.Item, ref["Item"].unique(),"Culture")
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    fourni = {"Pesticide": req.Pesticide, "Temperature": req.Temperature, "Precipitation": req.Precipitation}
    climat, source = completer_climat(area, req.Year, fourni)
    X = construire_ligne(area, item , req.Year, climat)

    rendement = float(get_model().predict(X)[0])
    latence_ms = (time.time() - debut) * 1000

    log_prediction(
        area=area,
        item=item,
        year=req.Year,
        pesticide=climat["Pesticide(t)"],
        temperature=climat["Avg_temp(c)"],
        precipitation=climat["Avg_rainfall(mm/Y)"],
        _yield=rendement,
        latency_ms=latence_ms,
        inputs=req.model_dump())

    return YieldPredict(Yield=round(rendement, 3), source_climat=source, climat_utilise=climat, avertissements=avertissements(area, item, req.Year))


# Endpoint recommendation selon données agronomiques
@app.post("/recommend", response_model=RecommendResponse, summary="Recommandation de culture", description="Permet de connaître les cultures ayant le meilleur rendement selon les caractéristiques fournies. ")
def recommend(req: RecommendRequest):
    debut = time.time()
    ref = get_reference()

    try:
        area = trouver_nom(req.Area, ref["Area"].unique(),"Pays")
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    fourni = {"Pesticide": req.Pesticide, "Temperature": req.Temperature, "Precipitation": req.Precipitation}
    climat, source = completer_climat(area, req.Year, fourni)

    #Cultures ayant un historique dans le pays
    cultures = sorted(ref.loc[ref["Area"] == area, "Item"].unique())

    #Une ligne par culture, prédites en un seul appel au modèle
    X = pd.concat([construire_ligne(area, c, req.Year, climat) for c in cultures], ignore_index=True)
    predictions = get_model().predict(X)
    classement = []
    for culture, prediction in zip(cultures, predictions):
        classement.append(ItemRecommendation(Item=culture, Yield=round(float(prediction), 3)))

    classement.sort(key=lambda r: r.Yield, reverse=True)

    meilleure = classement[0]
    log_prediction(area=area, item=meilleure.Item, year=req.Year,
                   pesticide=climat["Pesticide(t)"], temperature=climat["Avg_temp(c)"],
                   precipitation=climat["Avg_rainfall(mm/Y)"], _yield=meilleure.Yield,
                   latency_ms=(time.time() - debut) * 1000,
                   inputs={"route": "recommend", **req.model_dump()})

    return RecommendResponse(classement=classement, source_climat=source, climat_utilise=climat,
                             avertissements=avertissement_annee(req.Year))


# Endpoint de récupération des données (liste pays, culture..)
@app.get("/options", response_model=OptionsResponse, summary="Récupération informations", description="Pays, cultures disponibles par pays et période des données.")
def options():
    ref = get_reference()
    cultures_par_pays = ref.groupby("Area")["Item"].agg(lambda s: sorted(s.unique())).to_dict()
    return OptionsResponse(
        annees={"min": int(ref["Year"].min()), "max": int(ref["Year"].max())},
        cultures_par_pays=cultures_par_pays)


@app.get("/climat", response_model=ClimatResponse, summary="Récupération information par défaut", description="Valeurs de climat par défaut (données du pays et de l'année, sinon moyenne du pays).")
def climat_par_defaut(Area: str, Year: int):
    ref = get_reference()
    try:
        area = trouver_nom(Area, ref["Area"].unique(), "Pays")
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    valeurs, source = completer_climat(area, Year, {"Pesticide": None, "Temperature": None, "Precipitation": None})
    return ClimatResponse(source_climat=source, climat=valeurs)