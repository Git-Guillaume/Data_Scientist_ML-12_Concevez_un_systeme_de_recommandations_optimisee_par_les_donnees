import json
import pandas as pd
import os
from datetime import datetime
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent.parent
LOG_PATH = Path(os.getenv("LOG_PATH", str(BASE_DIR / "logs" / "predictions.jsonl")))

def init_logger():
    """
    Crée le dossier de log s'il n'existe pas.
    Appelé au démarrage de l'api dans lifespan()
    """
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    try:
        LOG_PATH.write_text(Path(LOG_PATH).read_text())
        lines = LOG_PATH.read_text().strip().split("\n")
        print(f"Logs récupérés: {len(lines)} entrées")
    except Exception as e:
        print(f"Aucun log existant (démarrage propre) ({e})")


def log_prediction(
        area: str,
        item: str,
        year: int,
        pesticide: float,
        temperature: float,
        precipitation: float,
        _yield:float,
        latency_ms: float,
        inputs: dict,

):
    """
    Enregistre une prediction dans le fichier JSONL.
    Chaque ligne = un appel API complet.
    """
    entry = {
        "timestamp": datetime.now().isoformat(),
        "Area": area,
        "Item": item,
        "Year": year,
        "Pesticide": pesticide,
        "Temperature": temperature,
        "Precipitation": precipitation,
        "Yield": _yield,
        "latency_ms": latency_ms,
        "inputs": inputs
    }
    with open(LOG_PATH, "a") as f:
        f.write(json.dumps(entry) + "\n")



def load_logs() -> pd.DataFrame:
    """
    Charge tous les logs depuis le fichier JSONL.
    Retourne une liste de dicts qui sera utilisé dans le dashboard Streamlit.
    """
    if not LOG_PATH.exists():
        return pd.DataFrame()
    with open(LOG_PATH, "r") as f:
        lines = [json.loads(line) for line in f if line.strip()]
        if not lines:
            return pd.DataFrame()
        return pd.DataFrame(lines)