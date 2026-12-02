import pytest
from src.api.model_loader import chargement_modele, get_model, get_reference, modele_charge
from src.api.service import construire_ligne


@pytest.fixture(scope="module", autouse=True)
def modele():
    """Charge le modèle et la table de référence une fois pour tous les tests de ce fichier."""
    chargement_modele()


def test_modele_charge():
    assert modele_charge() is True


def test_reference_colonnes():
    colonnes = {"Area", "Item", "Year", "Pesticide(t)", "Avg_temp(c)", "Avg_rainfall(mm/Y)", "Yield(t/ha)"}
    ref = get_reference()
    assert colonnes.issubset(ref.columns)
    assert ref.isna().sum().sum() == 0


def test_prediction_positive():
    climat = {"Pesticide(t)": 61903.0, "Avg_temp(c)": 10.41, "Avg_rainfall(mm/Y)": 867.0}
    prediction = get_model().predict(construire_ligne("France", "Maize", 2010, climat))
    assert len(prediction) == 1
    assert prediction[0] > 0


#def test_echec_notification():
#    assert False, "Echec volontaire pour tester les notifications CI"