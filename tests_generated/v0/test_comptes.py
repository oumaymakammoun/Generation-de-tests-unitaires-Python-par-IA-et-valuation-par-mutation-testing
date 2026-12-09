"""Tests générés automatiquement pour src/comptes.py (G-v2, run 2)."""

import pytest
from decimal import Decimal
from src.comptes import creer_compte, activer_compte, desactiver_compte, consulter_solde


# Objectif (creer_compte): Cas nominal avec valeurs valides, vérifie le dictionnaire retourné
def test_creer_compte_nominal():
    compte = creer_compte("12345", "Alice", 100.5)
    assert isinstance(compte, dict)
    assert compte["numero"] == "12345"
    assert compte["titulaire"] == "Alice"
    assert compte["solde"] == Decimal("100.5")
    assert compte["actif"] is True


# Objectif (creer_compte): Vérifie que le numéro vide lève ValueError
def test_creer_compte_numero_vide():
    with pytest.raises(ValueError) as exc:
        creer_compte("   ", "Bob", 0)
    assert "Le numéro de compte est obligatoire" in str(exc.value)


# Objectif (creer_compte): Vérifie que le titulaire vide lève ValueError
def test_creer_compte_titulaire_vide():
    with pytest.raises(ValueError) as exc:
        creer_compte("001", "   ", 0)
    assert "Le nom du titulaire est obligatoire" in str(exc.value)


# Objectif (creer_compte): Solde négatif doit lever ValueError
def test_creer_compte_solde_negative():
    with pytest.raises(ValueError) as exc:
        creer_compte("001", "Bob", -10)
    assert "Le solde initial doit être positif ou nul" in str(exc.value)


# Objectif (creer_compte): Valeur non numérique pour le solde doit lever ValueError
def test_creer_compte_solde_non_numerique():
    with pytest.raises(ValueError) as exc:
        creer_compte("001", "Bob", "abc")
    assert "Le solde initial doit être un nombre valide" in str(exc.value)


# Objectif (creer_compte): Bordure: solde initial à 0 doit être accepté
def test_creer_compte_solde_zero():
    compte = creer_compte("002", "Charlie", 0)
    assert compte["solde"] == Decimal("0")
    assert compte["actif"] is True


# Objectif (activer_compte): Active un compte désactivé et vérifie l'état
def test_activer_compte_nominal():
    compte = creer_compte("003", "Dana", 50)
    compte["actif"] = False
    activer_compte(compte)
    assert compte["actif"] is True


# Objectif (activer_compte): Passer un objet non-dictionnaire doit lever ValueError
def test_activer_compte_invalid_input():
    with pytest.raises(ValueError) as exc:
        activer_compte([1, 2, 3])
    assert "Compte invalide" in str(exc.value)


# Objectif (desactiver_compte): Désactive un compte actif et vérifie l'état
def test_desactiver_compte_nominal():
    compte = creer_compte("004", "Eve", 75)
    desactiver_compte(compte)
    assert compte["actif"] is False


# Objectif (desactiver_compte): Passer un objet non-dictionnaire doit lever ValueError
def test_desactiver_compte_invalid_input():
    with pytest.raises(ValueError) as exc:
        desactiver_compte(None)
    assert "Compte invalide" in str(exc.value)


# Objectif (consulter_solde): Compte actif retourne le solde correct
def test_consulter_solde_nominal():
    compte = creer_compte("005", "Frank", 200.25)
    solde = consulter_solde(compte)
    assert isinstance(solde, Decimal)
    assert solde == Decimal("200.25")


# Objectif (consulter_solde): Compte désactivé doit lever ValueError
def test_consulter_solde_compte_desactive():
    compte = creer_compte("006", "Grace", 10)
    desactiver_compte(compte)
    with pytest.raises(ValueError) as exc:
        consulter_solde(compte)
    assert "Le compte est désactivé" in str(exc.value)


# Objectif (consulter_solde): Absence de la clé 'solde' doit lever ValueError
def test_consulter_solde_missing_solde():
    compte = creer_compte("007", "Heidi", 5)
    del compte["solde"]
    with pytest.raises(ValueError) as exc:
        consulter_solde(compte)
    assert "Solde introuvable" in str(exc.value)


# Objectif (consulter_solde): Passer un type non-dictionnaire doit lever ValueError
def test_consulter_solde_invalid_type():
    with pytest.raises(ValueError) as exc:
        consulter_solde(123)
    assert "Compte invalide" in str(exc.value)
