"""Tests générés automatiquement pour src/module_1.py (G-v1, run 1)."""

import pytest
from src.module_1 import calculer_remise


# Objectif (calculer_remise): Vérifie le calcul sans remise pour une petite quantité
def test_calculer_remise_no_discount():
    assert calculer_remise(10.0, 5) == 50.0


# Objectif (calculer_remise): Applique 10% de remise pour quantité entre 10 et 49
def test_calculer_remise_10_percent():
    assert calculer_remise(20.0, 15) == 20.0*15*0.9


# Objectif (calculer_remise): Applique 20% de remise pour quantité >= 50
def test_calculer_remise_20_percent():
    assert calculer_remise(5.0, 50) == 5.0*50*0.8


# Objectif (calculer_remise): Lève ValueError pour prix négatif
def test_calculer_remise_invalid_price():
    with pytest.raises(ValueError):
        calculer_remise(-1.0, 10)


# Objectif (calculer_remise): Lève ValueError pour quantité <= 0
def test_calculer_remise_invalid_quantity():
    with pytest.raises(ValueError):
        calculer_remise(10.0, 0)
