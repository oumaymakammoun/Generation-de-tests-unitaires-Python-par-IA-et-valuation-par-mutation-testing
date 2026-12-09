"""Tests générés automatiquement pour src/module_1.py (G-v1, run 1)."""

import pytest
from src.module_1 import calculer_remise


# Objectif (calculer_remise): returns total without discount for quantity less than 10
def test_no_discount():
    assert calculer_remise(10.0, 5) == 50.0


# Objectif (calculer_remise): applies 10% discount for quantity between 10 and 49
def test_discount_10_percent():
    assert calculer_remise(20.0, 15) == 20.0*15*0.9


# Objectif (calculer_remise): applies 20% discount for quantity 50 or more
def test_discount_20_percent():
    assert calculer_remise(5.0, 60) == 5.0*60*0.8


# Objectif (calculer_remise): raises ValueError when price is negative
def test_invalid_negative_price():
    with pytest.raises(ValueError):
        calculer_remise(-1.0, 10)


# Objectif (calculer_remise): raises ValueError when quantity is zero or negative
def test_invalid_nonpositive_quantity():
    with pytest.raises(ValueError):
        calculer_remise(10.0, 0)
    with pytest.raises(ValueError):
        calculer_remise(10.0, -5)
