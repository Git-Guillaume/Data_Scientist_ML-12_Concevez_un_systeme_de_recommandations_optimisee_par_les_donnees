import pytest

from src.api.service import trouver_nom, completer_climat

AUCUN = {"Pesticide": None, "Temperature": None, "Precipitation": None}


def test_trouver_nom_insensible_casse(reference):
    assert trouver_nom("france", reference["Area"].unique(), "Pays") == "France"


def test_climat_donnees_pays_annee(reference):
    valeurs, source = completer_climat("France", 2010, AUCUN)
    assert source == "donnees_pays_annee"
    assert valeurs["Avg_temp(c)"] == pytest.approx(10.41)


def test_trouver_nom_inconnu(reference):
    with pytest.raises(ValueError, match="France"):
        trouver_nom("Frnace", reference["Area"].unique(), "Pays")


def test_climat_moyenne_pays(reference):
    valeurs, source = completer_climat("France", 2020, {"Pesticide": None, "Temperature": None, "Precipitation": None})
    assert source == "moyenne_pays"
    assert valeurs["Avg_temp(c)"] == pytest.approx(10.273, abs=0.01)


def test_climat_partiel(reference):
    valeurs, source = completer_climat("France",2010, {"Pesticide": None, "Temperature": 5, "Precipitation": None})
    assert source == "partiel"
    assert valeurs["Avg_temp(c)"] == pytest.approx(5)
    assert valeurs["Avg_rainfall(mm/Y)"] == pytest.approx(867)