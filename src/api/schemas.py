from pydantic import BaseModel, Field
from typing import Optional, Dict


class Contexte(BaseModel):
    """Contexte d'une parcelle : pays, années et climat (facultatif)."""
    Area: str = Field(..., description="Pays", examples=["France"])
    Year: int = Field(..., ge=1900, le=2100, description="Années", examples=[2000])
    Pesticide: Optional[float] = Field(None, ge=0,  description="Pesticide utilisé (tonnes), facultatif", examples=[550.5])
    Temperature: Optional[float] = Field(None, ge=-60, le=60, description="Température moyenne annuelle (°C), facultatif", examples=[27.5])
    Precipitation: Optional[float] = Field(None, ge=0, description="Précipitation annuelle (mm), facultatif", examples=[1000])


class PredictRequest(Contexte):
    """Entrée de POST/predict : le contexte et la culture."""
    Item: str = Field(..., description="Type de culture", examples=["Maize"])


class RecommendRequest(Contexte):
    """Entrée de POST/recommend : le contexte seul."""


class HealthResponse(BaseModel):
    """Réponse de GET/health."""
    status:       str  = Field(..., description="ok ou error")
    model_loaded: bool = Field(..., description="Modèle chargé en mémoire")


class YieldPredict(BaseModel):
    """Réponse de POST/predict : Prédiction du rendement selon contexte."""
    Yield: float= Field(description="Rendement prédit (t/ha)")
    source_climat: str = Field(..., description="fourni, partiel, donnees_pays ou moyenne_pays")
    climat_utilise: Dict[str, float] = Field(description="Valeurs de climat utilisées pour la prédiction")
    avertissements: list[str] = Field(default_factory=list)


class ItemRecommendation(BaseModel):
    Item: str = Field(description="Type de culture")
    Yield: float= Field(description="Rendement prédit (t/ha)")


class RecommendResponse(BaseModel):
    """Réponse de POST /recommend : cultures classées par rendement décroissant."""
    classement: list[ItemRecommendation]
    source_climat: str
    climat_utilise: Dict[str, float]
    avertissements: list[str] = Field(default_factory=list)


class OptionsResponse(BaseModel):
    """Réponse de GET /options : valeurs acceptées par l'API."""
    annees: Dict[str, int] = Field(description="Période des données (min et max)")
    cultures_par_pays: Dict[str, list[str]] = Field(description="Cultures ayant un historique, par pays")


class ClimatResponse(BaseModel):
    """Réponse de GET /climat : valeurs de climat par défaut pour un pays et une année."""
    source_climat: str
    climat: Dict[str, float]


