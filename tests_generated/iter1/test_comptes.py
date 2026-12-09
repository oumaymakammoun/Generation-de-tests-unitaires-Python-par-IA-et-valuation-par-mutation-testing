"""Tests générés automatiquement pour src/comptes.py (G-v2, run 2)."""

import pytest
from decimal import Decimal
from src.comptes import creer_compte, activer_compte, desactiver_compte, consulter_solde
from src.comptes import consulter_solde
from src.comptes import creer_compte, activer_compte
from src.comptes import creer_compte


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

# Renforcement mutant cr_src.comptes_c1e4200c (consulter_solde): Vérifier que consulter_solde lève ValueError quand la clé 'actif' est absente, ce qui tue le mutant cr_src.comptes_c1e4200c.
def test_consulter_solde_missing_actif_key():
    compte = {"numero": "008", "titulaire": "Ivy", "solde": Decimal("10")}
    with pytest.raises(ValueError) as exc:
        consulter_solde(compte)
    assert "Le compte est désactivé" in str(exc.value)

# Renforcement mutant cr_src.comptes_fd831700 (activer_compte): Vérifie que activer_compte lève ValueError lorsqu'un dictionnaire ne contient pas la clé 'actif'. Le mutant ne lève pas d'exception, ce qui fait échouer le test.
def test_activer_compte_missing_actif_key():
    # Crée un compte valide puis supprime la clé 'actif'
    compte = creer_compte("009", "Jack", 10)
    del compte["actif"]
    with pytest.raises(ValueError) as exc:
        activer_compte(compte)
    assert "Compte invalide" in str(exc.value)

# Renforcement mutant cr_src.comptes_497c0ce8 (creer_compte): Vérifie que l'appel de creer_compte sans solde_initial retourne un solde de 0, ce qui échoue avec le mutant qui initialise à 1.
def test_creer_compte_default_solde_zero():
    compte = creer_compte("010", "Laura")
    assert isinstance(compte, dict)
    assert compte["solde"] == Decimal("0")
    assert compte["actif"] is True

# Renforcement mutant cr_src.comptes_d7e4ee0b (creer_compte): Vérifie que la valeur par défaut du paramètre solde_initial est 0, ce qui tue le mutant qui l'a changée à -1.
def test_creer_compte_default_parameter_is_zero():
    # La fonction a trois paramètres, le dernier possède une valeur par défaut.
    defaults = creer_compte.__defaults__
    assert defaults is not None, "La fonction devrait avoir une valeur par défaut"
    # Le premier (et unique) élément des defaults correspond à solde_initial.
    assert defaults[0] == 0, "La valeur par défaut de solde_initial doit être 0"

# Renforcement mutant cr_src.comptes_61bb2195 (creer_compte): Vérifie que la création d'un compte avec un solde légèrement négatif (>-1) lève ValueError, ce qui fait échouer le mutant qui accepte ce solde.
def test_creer_compte_solde_negative_small():
    with pytest.raises(ValueError) as exc:
        creer_compte("011", "Kate", -0.5)
    assert "Le solde initial doit être positif ou nul" in str(exc.value)
