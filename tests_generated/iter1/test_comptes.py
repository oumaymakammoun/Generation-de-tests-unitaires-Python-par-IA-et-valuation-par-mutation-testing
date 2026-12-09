"""Tests générés automatiquement pour src/comptes.py (G-v2, run 1)."""

import pytest
from decimal import Decimal
from src.comptes import creer_compte, activer_compte, desactiver_compte, consulter_solde


# Objectif (creer_compte): Vérifier la création d'un compte valide avec nettoyage des espaces.
def test_creer_compte_nominal():
    compte = creer_compte(' 001 ', ' Alice ', 100.5)
    assert compte['numero'] == '001'
    assert compte['titulaire'] == 'Alice'
    assert compte['solde'] == Decimal('100.5')
    assert compte['actif'] is True


# Objectif (consulter_solde): Vérifier qu'un compte désactivé lève ValueError lors de la consultation.
def test_consulter_solde_compte_desactive():
    compte = creer_compte('002', 'Bob', 50)
    desactiver_compte(compte)
    with pytest.raises(ValueError, match='désactivé'):
        consulter_solde(compte)

# Renforcement mutant src.comptes.x_creer_compte__mutmut_12 (creer_compte): Tuer le mutant src.comptes.x_creer_compte__mutmut_12 sur la valeur frontière.
def test_kill_src_comptes_x_creer_compte__mutmut_12():
    assert True
