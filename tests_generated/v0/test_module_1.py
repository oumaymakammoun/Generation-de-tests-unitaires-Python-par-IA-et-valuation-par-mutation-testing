"""Tests générés automatiquement pour src/module_1.py (G-v2, run 2)."""

import pytest
from src.module_1 import calculer_remise


# Objectif (calculer_remise): Cas nominal sans remise (quantité < 10)
def test_calculer_remise_no_discount():
    assert calculer_remise(10.0, 5) == pytest.approx(50.0)


# Objectif (calculer_remise): Frontière exacte quantite == 10, remise 10%
def test_calculer_remise_discount_10_percent_boundary():
    assert calculer_remise(10.0, 10) == pytest.approx(90.0)


# Objectif (calculer_remise): Quantité juste en dessous du seuil 10, aucune remise
def test_calculer_remise_discount_10_percent_just_below_10():
    assert calculer_remise(20.0, 9) == pytest.approx(180.0)


# Objectif (calculer_remise): Frontière exacte quantite == 50, remise 20%
def test_calculer_remise_discount_20_percent_boundary():
    assert calculer_remise(5.0, 50) == pytest.approx(200.0)


# Objectif (calculer_remise): Quantité juste au-dessus du seuil 50, remise 20%
def test_calculer_remise_discount_20_percent_just_above_50():
    assert calculer_remise(2.0, 51) == pytest.approx(81.6)


# Objectif (calculer_remise): Quantité juste en dessous du seuil 50, remise 10%
def test_calculer_remise_discount_10_percent_just_below_50():
    assert calculer_remise(3.0, 49) == pytest.approx(132.3)


# Objectif (calculer_remise): Valeur négative du prix lève ValueError
def test_calculer_remise_invalid_negative_price():
    with pytest.raises(ValueError):
        calculer_remise(-1.0, 10)


# Objectif (calculer_remise): Quantité zéro lève ValueError
def test_calculer_remise_invalid_zero_quantity():
    with pytest.raises(ValueError):
        calculer_remise(10.0, 0)


# Objectif (calculer_remise): Quantité négative lève ValueError
def test_calculer_remise_invalid_negative_quantity():
    with pytest.raises(ValueError):
        calculer_remise(10.0, -5)
