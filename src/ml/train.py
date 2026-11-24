import json
import os
import sys
from pathlib import Path
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_PATH = Path(os.getenv("DATA_PATH", BASE_DIR / "data" / "02_traitee" / "CYP_yield_merged.csv"))
MODEL_PATH = Path(os.getenv("MODEL_PATH", BASE_DIR / "models" / "rf.joblib"))
METRICS_PATH = MODEL_PATH.with_name("metrics.json")

SEED = 42
CIBLE = "Yield(t/ha)"
CATEGORIELLES = ["Area", "Item"]
NUMERIQUES = ["Year", "Pesticide(t)", "Avg_temp(c)", "Avg_rainfall(mm/Y)"]
HYPERPARAMETRES = {"n_estimators": 200, "min_samples_leaf": 1, "max_features": 0.7}
SEUILS = {"R2_min": float(os.getenv("R2_MIN", 0.95)), "RMSE_max": float(os.getenv("RMSE_MAX", 1.6))}


def charger_donnees() -> pd.DataFrame:
    """Lit le jeu de données consolidé."""
    return pd.read_csv(DATA_PATH)


def creer_pipeline() -> Pipeline:
    """Prétraitement (OneHot + MinMax) suivi de la forêt aléatoire."""
    prepro = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORIELLES),
        ("num", MinMaxScaler(), NUMERIQUES)])
    return Pipeline([("prepro", prepro),
                     ("modele", RandomForestRegressor(random_state=SEED, n_jobs=-1, **HYPERPARAMETRES))])


def evaluer(y_vrai, y_pred) -> dict:
    """RMSE, MAE (t/ha) et R2."""
    return {"RMSE": round(root_mean_squared_error(y_vrai, y_pred), 3),
            "MAE": round(mean_absolute_error(y_vrai, y_pred), 3),
            "R2": round(r2_score(y_vrai, y_pred), 3)}


def main():
    df = charger_donnees()
    X, y = df.drop(columns=[CIBLE]), df[CIBLE]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=SEED, stratify=df["Item"])

    modele = creer_pipeline()
    modele.fit(X_train, y_train)
    metriques = evaluer(y_test, modele.predict(X_test))
    print("Métriques sur le jeu de test :", metriques)
    print("Seuils appliqués :", SEUILS)

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    METRICS_PATH.write_text(json.dumps({**metriques, "seuils": SEUILS}, indent=2))

    if metriques["R2"] < SEUILS["R2_min"] or metriques["RMSE"] > SEUILS["RMSE_max"]:
        print("Dépassement des seuils de tolérance des métriques du modèle.")
        sys.exit(1)

    joblib.dump(modele, MODEL_PATH, compress=3)
    print(f"Modèle enregistré : {MODEL_PATH}")


if __name__ == "__main__":
    main()