import difflib
import pandas as pd
from src.api.model_loader import get_reference

COLONNES_CLIMAT = {"Pesticide": "Pesticide(t)",
                   "Temperature": "Avg_temp(c)",
                   "Precipitation": "Avg_rainfall(mm/Y)"}


def trouver_nom(valeur: str, valides, champ: str) -> str:
    """Renvoie le nom exact présent dans les données (insensible à la casse), sinon lève ValueError."""
    index = {v.lower(): v for v in valides}
    cle = valeur.strip().lower()
    if cle in index:
        return index[cle]
    proches = difflib.get_close_matches(cle, index.keys(), n=3)
    suggestion = f" Vouliez-vous dire : {[index[p] for p in proches]} ?" if proches else ""
    raise ValueError(f"{champ} inconnu : '{valeur}'.{suggestion}")


def completer_climat(area: str, year: int, fourni: dict):
    """Complète le climat manquant. "fourni" : {"Pesticide" : x ou None, "Temperature" : ..., "Precipitation" : ...}.
    Renvoie (valeurs avec les noms de colonnes du modèle, source)."""
    ref = get_reference()
    colonnes = list(COLONNES_CLIMAT.values())

    sous = ref[(ref["Area"] == area) & (ref["Year"] == year)]
    if not sous.empty:
        defaut = sous[colonnes].mean()
        origine = "donnees_pays_annee"
    else:
        defaut = ref[ref["Area"] == area][colonnes].mean()
        origine = "moyenne_pays"

    valeurs = {}
    for champ, colonne in COLONNES_CLIMAT.items():
        valeurs[colonne] = fourni[champ] if fourni[champ] is not None else round(float(defaut[colonne]),3)

    nb_fournis = sum(v is not None for v in fourni.values())
    if nb_fournis == 3:
        source = "fourni"
    elif nb_fournis > 0:
        source = "partiel"
    else:
        source = origine
    return valeurs, source


def construire_ligne(area: str, item: str, year: int, climat: dict) -> pd.DataFrame:
    """Une ligne au format attendu par le modèle (mêmes noms de colonnes qu'à l'entraînement)."""
    return pd.DataFrame([{"Area": area, "Item": item, "Year": year, **climat}])


def avertissements(area: str, item: str, year: int) -> list:
    """Messages d'alerte sur la fiabilité de la prédiction."""
    ref = get_reference()
    messages = avertissement_annee(year)
    if ref[(ref["Area"] == area) & (ref["Item"] == item)].empty:
        messages.append(f"Aucun historique de {item} en {area} dans les données : prédiction peu fiable.")
    return messages


def avertissement_annee(year: int) -> list:
    """Alerte si l'année est hors de la période des données."""
    ref = get_reference()
    if year < ref["Year"].min() or year > ref["Year"].max():
        return [f"Année hors de la période des données ({ref['Year'].min()}-{ref['Year'].max()}) : "
                "le modèle ne prolonge pas de tendance, la prédiction se comporte comme pour l'année connue la plus proche."]
    return []