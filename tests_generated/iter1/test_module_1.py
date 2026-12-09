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

# Renforcement mutant cr_src.module_1_f82e5c04 (calculer_remise): Vérifie que le prix à 0 n'entraîne pas d'exception dans la version originale mais déclenche ValueError dans le mutant, tuant ainsi le mutant.
def test_calculer_remise_zero_price_no_error():
    assert calculer_remise(0.0, 10) == pytest.approx(0.0)

# Renforcement mutant cr_src.module_1_18ef4028 (calculer_remise): Vérifie qu'un prix positif inférieur à 1 n'entraîne pas d'exception dans la version originale mais lève ValueError dans le mutant, tuant ainsi le mutant.
def test_calculer_remise_small_price_no_error():
    assert calculer_remise(0.5, 10) == pytest.approx(4.5)

# Renforcement mutant cr_src.module_1_3abd944f (calculer_remise): Vérifie que la fonction ne lève pas d'exception pour quantite=1, ce qui tue le mutant qui lèverait ValueError dans ce cas.
def test_calculer_remise_quantity_one_no_error():
    # Prix positif quelconque, quantité égale à 1 (pas de remise)
    assert calculer_remise(10.0, 1) == pytest.approx(10.0)
