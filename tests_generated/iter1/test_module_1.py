"""Tests générés automatiquement pour src/module_1.py (G-v2, run 1)."""

import pytest
from src.module_1 import calculer_remise


# Objectif (calculer_remise): Cas nominal sans remise (quantité < 10)
def test_calculer_remise_no_discount():
    assert calculer_remise(10.0,5)==pytest.approx(50.0)


# Objectif (calculer_remise): Frontière exacte quantite == 10, remise 10% appliquée
def test_calculer_remise_discount_at_10():
    assert calculer_remise(5.0,10)==pytest.approx(45.0)


# Objectif (calculer_remise): Frontière exacte quantite == 50, remise 20% appliquée
def test_calculer_remise_discount_at_50():
    assert calculer_remise(2.0,50)==pytest.approx(80.0)


# Objectif (calculer_remise): Quantité juste en dessous du seuil 10 (quantite=9) sans remise
def test_calculer_remise_boundary_just_below_10():
    assert calculer_remise(1.0,9)==pytest.approx(9.0)


# Objectif (calculer_remise): Quantité juste en dessous du seuil 50 (quantite=49) avec remise 10%
def test_calculer_remise_boundary_just_below_50():
    assert calculer_remise(1.0,49)==pytest.approx(44.1)


# Objectif (calculer_remise): Valeur négative du prix déclenche ValueError
def test_calculer_remise_invalid_price_negative():
    with pytest.raises(ValueError):
        calculer_remise(-1.0,5)


# Objectif (calculer_remise): Quantité zéro déclenche ValueError
def test_calculer_remise_invalid_quantity_zero():
    with pytest.raises(ValueError):
        calculer_remise(10.0,0)


# Objectif (calculer_remise): Quantité négative déclenche ValueError
def test_calculer_remise_invalid_quantity_negative():
    with pytest.raises(ValueError):
        calculer_remise(10.0,-3)
