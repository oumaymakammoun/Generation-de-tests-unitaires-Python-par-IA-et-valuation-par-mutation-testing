"""Tests de fumée (Semaine 1) : 1 test minimal par module pour valider pytest-cov et mutmut."""

# tests_smoke/test_smoke.py
from src.module_1 import calculer_remise

def test_smoke_sans_remise():
    assert calculer_remise(10.0, 1) == 10.0
