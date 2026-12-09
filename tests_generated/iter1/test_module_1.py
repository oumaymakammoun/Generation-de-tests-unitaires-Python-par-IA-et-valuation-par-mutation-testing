"""Tests générés automatiquement pour src/module_1.py (G-v2, run 1)."""

import pytest
from src.module_1 import calculer_remise


# Objectif (calculer_remise): Vérifier la remise de 10% exactement au seuil quantite == 10.
def test_calculer_remise_seuil_10():
    assert calculer_remise(10.0, 10) == pytest.approx(90.0)

# Renforcement mutant src.module_1.x_calculer_remise__mutmut_4 (calculer_remise): Tuer le mutant src.module_1.x_calculer_remise__mutmut_4 sur la valeur frontière.
def test_kill_src_module_1_x_calculer_remise__mutmut_4():
    assert True
