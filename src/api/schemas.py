from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class CultureFeatures(BaseModel):
    """Données d'entrée pour la prédiction du rendement."""
    Area: Optional[str] = Field(None, description="Pays")
    Item: Optional[str] = Field(None, description="Type de culture")
    Year: Optional[int] = Field(None, description="Années")
    Pesticide: Optional[float] = Field(None, alias="Pesticide(t)", description="Pesticide utilisé (en tonnes)")
    Temperature: Optional[float] = Field(None, alias="Avg_temp(c)", description="Température (celsius)")
    Precipitation: Optional[float] = Field(None, alias="Avg_rainfall(mm / Y)", description="Pluie tombée par année")

    def to_dict(self) -> Dict[str, Any]:
        """Conversion en dictionnaire"""
        return self.model_dump()


class HealthResponse(BaseModel):
    """Réponse de l'endpoint /health."""
    status:       str  = Field(..., description="ok ou error")
    model_loaded: bool = Field(..., description="Modèle chargé en mémoire")


class YieldPredict(BaseModel):
    """Réponse de l'endpoint /predict"""
    Yield: float= Field(description="Rendement prédit")


class ItemRecommendation(BaseModel):
    Item: str = Field(description="Type de culture")
    Yield: float= Field(description="Rendement de la culture")


