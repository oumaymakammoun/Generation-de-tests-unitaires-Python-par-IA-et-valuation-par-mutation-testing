"""Tests générés automatiquement pour src/module_1.py (G-v2, run 1)."""

import pytest
from src.module_1 import calculer_remise


# Objectif (calculer_remise): Cas nominal avec quantité < 10, pas de remise
def test_calculer_remise_nominal_no_discount():
    assert calculer_remise(10.0, 5) == pytest.approx(50.0)


# Objectif (calculer_remise): Frontière exacte quantite == 10, remise 10% appliquée
def test_calculer_remise_seuil_10_exact():
    assert calculer_remise(20.0, 10) == pytest.approx(180.0)


# Objectif (calculer_remise): Frontière exacte quantite == 50, remise 20% appliquée
def test_calculer_remise_seuil_50_exact():
    assert calculer_remise(5.0, 50) == pytest.approx(200.0)


# Objectif (calculer_remise): Juste en dessous du seuil 10, aucune remise
def test_calculer_remise_boundary_quantity_9():
    assert calculer_remise(15.0, 9) == pytest.approx(135.0)


# Objectif (calculer_remise): Juste en dessous du seuil 50, remise 10% appliquée
def test_calculer_remise_boundary_quantity_49():
    assert calculer_remise(2.0, 49) == pytest.approx(88.2)


# Objectif (calculer_remise): Valeur négative du prix déclenche ValueError
def test_calculer_remise_invalid_negative_price():
    with pytest.raises(ValueError):
        calculer_remise(-1.0, 5)


# Objectif (calculer_remise): Quantité zéro déclenche ValueError
def test_calculer_remise_invalid_zero_quantity():
    with pytest.raises(ValueError):
        calculer_remise(10.0, 0)


# Objectif (calculer_remise): Quantité négative déclenche ValueError
def test_calculer_remise_invalid_negative_quantity():
    with pytest.raises(ValueError):
        calculer_remise(10.0, -3)
