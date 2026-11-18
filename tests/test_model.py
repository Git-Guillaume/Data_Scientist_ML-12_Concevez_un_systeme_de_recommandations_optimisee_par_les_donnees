from src.api.model_loader import chargement_modele, get_model, get_reference, modele_charge


def test_get_model():
    """Vérifie que le model se charge correctement."""
    assert get_model() is not None


def test_reference_loads():
    """Vérifie que le fichier référence est chargé."""
    assert get_reference() is not None


def test_modele_charge():
    """Vérifie que la valeur retournée est True"""
    assert modele_charge() == True