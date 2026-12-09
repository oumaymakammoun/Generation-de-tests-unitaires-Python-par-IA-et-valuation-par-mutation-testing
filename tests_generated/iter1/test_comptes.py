"""Tests générés automatiquement pour src/comptes.py (G-v2, run 1)."""

import pytest
from src.comptes import creer_compte, activer_compte, desactiver_compte, consulter_solde
from decimal import Decimal
from src.comptes import creer_compte


# Objectif (creer_compte): Cas nominal avec valeurs valides
def test_creer_compte_nominal():
    compte = creer_compte("12345", "Alice", 100.5)
    assert isinstance(compte, dict)
    assert compte["numero"] == "12345"
    assert compte["titulaire"] == "Alice"
    from decimal import Decimal
    assert compte["solde"] == Decimal("100.5")
    assert compte["actif"] is True


# Objectif (creer_compte): Valeur vide pour le numéro doit lever ValueError
def test_creer_compte_numero_vide():
    with pytest.raises(ValueError) as exc:
        creer_compte("   ", "Bob", 0)
    assert "Le numéro de compte est obligatoire" in str(exc.value)


# Objectif (creer_compte): Valeur vide pour le titulaire doit lever ValueError
def test_creer_compte_titulaire_vide():
    with pytest.raises(ValueError) as exc:
        creer_compte("001", "   ", 0)
    assert "Le nom du titulaire est obligatoire" in str(exc.value)


# Objectif (creer_compte): Solde négatif doit lever ValueError
def test_creer_compte_solde_negative():
    with pytest.raises(ValueError) as exc:
        creer_compte("001", "Bob", -10)
    assert "Le solde initial doit être positif ou nul" in str(exc.value)


# Objectif (creer_compte): Solde non numérique doit lever ValueError
def test_creer_compte_solde_non_numeric():
    with pytest.raises(ValueError) as exc:
        creer_compte("001", "Bob", "abc")
    assert "Le solde initial doit être un nombre valide" in str(exc.value)


# Objectif (creer_compte): Solde infini doit lever ValueError
def test_creer_compte_solde_infinite():
    with pytest.raises(ValueError) as exc:
        creer_compte("001", "Bob", float('inf'))
    assert "Le solde initial doit être positif ou nul" in str(exc.value)


# Objectif (activer_compte): Activation d'un compte désactivé
def test_activer_compte_nominal():
    compte = {"numero":"001","titulaire":"Bob","solde":0,"actif":False}
    activer_compte(compte)
    assert compte["actif"] is True


# Objectif (activer_compte): Passer un type non-dict doit lever ValueError
def test_activer_compte_invalid_input():
    with pytest.raises(ValueError) as exc:
        activer_compte(123)
    assert "Compte invalide" in str(exc.value)


# Objectif (activer_compte): Dict sans clé 'actif' doit lever ValueError
def test_activer_compte_missing_key():
    with pytest.raises(ValueError) as exc:
        activer_compte({"numero":"001"})
    assert "Compte invalide" in str(exc.value)


# Objectif (desactiver_compte): Désactivation d'un compte actif
def test_desactiver_compte_nominal():
    compte = {"numero":"001","titulaire":"Bob","solde":0,"actif":True}
    desactiver_compte(compte)
    assert compte["actif"] is False


# Objectif (desactiver_compte): Passer un type non-dict doit lever ValueError
def test_desactiver_compte_invalid_input():
    with pytest.raises(ValueError) as exc:
        desactiver_compte(None)
    assert "Compte invalide" in str(exc.value)


# Objectif (desactiver_compte): Dict sans clé 'actif' doit lever ValueError
def test_desactiver_compte_missing_key():
    with pytest.raises(ValueError) as exc:
        desactiver_compte({"numero":"001"})
    assert "Compte invalide" in str(exc.value)


# Objectif (consulter_solde): Retour du solde d'un compte actif
def test_consulter_solde_nominal():
    from decimal import Decimal
    compte = {"numero":"001","titulaire":"Bob","solde":Decimal("250.75"),"actif":True}
    solde = consulter_solde(compte)
    assert isinstance(solde, Decimal)
    assert solde == Decimal("250.75")


# Objectif (consulter_solde): Compte désactivé doit lever ValueError
def test_consulter_solde_inactif():
    compte = {"numero":"001","titulaire":"Bob","solde":0,"actif":False}
    with pytest.raises(ValueError) as exc:
        consulter_solde(compte)
    assert "Le compte est désactivé" in str(exc.value)


# Objectif (consulter_solde): Absence de la clé 'solde' doit lever ValueError
def test_consulter_solde_missing_solde():
    compte = {"numero":"001","titulaire":"Bob","actif":True}
    with pytest.raises(ValueError) as exc:
        consulter_solde(compte)
    assert "Solde introuvable" in str(exc.value)


# Objectif (consulter_solde): Passer un type non-dict doit lever ValueError
def test_consulter_solde_invalid_input():
    with pytest.raises(ValueError) as exc:
        consulter_solde("not a dict")
    assert "Compte invalide" in str(exc.value)

# Renforcement mutant src.comptes.x_creer_compte__mutmut_12 (creer_compte): Vérifier qu'un solde initial nul est accepté; le mutant le rejette incorrectement.
def test_creer_compte_solde_zero():
    compte = creer_compte("001", "Bob", 0)
    assert isinstance(compte, dict)
    assert compte["solde"] == Decimal("0")
    assert compte["actif"] is True
