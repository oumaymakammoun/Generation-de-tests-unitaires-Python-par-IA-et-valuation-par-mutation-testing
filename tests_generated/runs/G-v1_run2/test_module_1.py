"""Tests générés automatiquement pour src/module_1.py (G-v1, run 2)."""

import pytest
from src.module_1 import calculer_remise


# Objectif (calculer_remise): Vérifie que la remise de 20% est appliquée pour une quantité >= 50
def test_remise_quantity_50_or_more():
    assert calculer_remise(10.0, 50) == 10.0*50*0.8
    assert calculer_remise(5.5, 100) == 5.5*100*0.8


# Objectif (calculer_remise): Vérifie que la remise de 10% est appliquée pour une quantité entre 10 et 49
def test_remise_quantity_between_10_and_49():
    assert calculer_remise(20.0, 10) == 20.0*10*0.9
    assert calculer_remise(7.5, 30) == 7.5*30*0.9


# Objectif (calculer_remise): Vérifie qu'aucune remise n'est appliquée pour une quantité < 10
def test_no_discount_below_10():
    assert calculer_remise(15.0, 1) == 15.0*1
    assert calculer_remise(3.33, 9) == 3.33*9


# Objectif (calculer_remise): Vérifie que ValueError est levée pour un prix négatif
def test_invalid_price_raises():
    with pytest.raises(ValueError):
        calculer_remise(-5.0, 10)


# Objectif (calculer_remise): Vérifie que ValueError est levée pour une quantité <= 0
def test_invalid_quantity_raises():
    with pytest.raises(ValueError):
        calculer_remise(10.0, 0)
    with pytest.raises(ValueError):
        calculer_remise(10.0, -3)
