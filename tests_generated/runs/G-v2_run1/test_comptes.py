"""Tests générés automatiquement pour src/comptes.py (G-v2, run 1)."""

import pytest
from decimal import Decimal
from src.comptes import creer_compte, activer_compte, desactiver_compte, consulter_solde


# Objectif (creer_compte): Création d'un compte valide avec solde positif
def test_creer_compte_nominal():
    compte = creer_compte('12345', 'Alice', 100.5)
    assert compte['numero'] == '12345'
    assert compte['titulaire'] == 'Alice'
    assert compte['solde'] == Decimal('100.5')
    assert compte['actif'] is True


# Objectif (creer_compte): Vérifie que le numéro vide lève ValueError
def test_creer_compte_numero_vide():
    with pytest.raises(ValueError) as exc:
        creer_compte('', 'Bob')
    assert 'Le numéro de compte est obligatoire' in str(exc.value)


# Objectif (creer_compte): Vérifie que le titulaire vide lève ValueError
def test_creer_compte_titulaire_vide():
    with pytest.raises(ValueError) as exc:
        creer_compte('001', '   ')
    assert 'Le nom du titulaire est obligatoire' in str(exc.value)


# Objectif (creer_compte): Solde négatif doit lever ValueError
def test_creer_compte_solde_negative():
    with pytest.raises(ValueError) as exc:
        creer_compte('001', 'Bob', -10)
    assert 'Le solde initial doit être positif ou nul' in str(exc.value)


# Objectif (creer_compte): Valeur non numérique du solde lève ValueError
def test_creer_compte_solde_non_numerique():
    with pytest.raises(ValueError) as exc:
        creer_compte('001', 'Bob', 'abc')
    assert 'Le solde initial doit être un nombre valide' in str(exc.value)


# Objectif (creer_compte): Solde infini lève ValueError
def test_creer_compte_solde_infinite():
    with pytest.raises(ValueError) as exc:
        creer_compte('001', 'Bob', float('inf'))
    assert 'Le solde initial doit être positif ou nul' in str(exc.value)


# Objectif (activer_compte): Active un compte désactivé
def test_activer_compte_nominal():
    compte = {'numero':'001','titulaire':'Bob','solde':Decimal('0'),'actif':False}
    activer_compte(compte)
    assert compte['actif'] is True


# Objectif (activer_compte): Passer un objet non-dict lève ValueError
def test_activer_compte_invalid_input():
    with pytest.raises(ValueError) as exc:
        activer_compte(['not','a','dict'])
    assert 'Compte invalide' in str(exc.value)


# Objectif (activer_compte): Dict sans clé 'actif' lève ValueError
def test_activer_compte_missing_actif_key():
    with pytest.raises(ValueError) as exc:
        activer_compte({'numero':'001'})
    assert 'Compte invalide' in str(exc.value)


# Objectif (desactiver_compte): Désactive un compte actif
def test_desactiver_compte_nominal():
    compte = {'numero':'001','titulaire':'Bob','solde':Decimal('10'),'actif':True}
    desactiver_compte(compte)
    assert compte['actif'] is False


# Objectif (desactiver_compte): Passer un objet non-dict lève ValueError
def test_desactiver_compte_invalid_input():
    with pytest.raises(ValueError) as exc:
        desactiver_compte(123)
    assert 'Compte invalide' in str(exc.value)


# Objectif (consulter_solde): Retourne le solde d'un compte actif
def test_consulter_solde_nominal():
    compte = {'numero':'001','titulaire':'Bob','solde':Decimal('250.75'),'actif':True}
    solde = consulter_solde(compte)
    assert solde == Decimal('250.75')


# Objectif (consulter_solde): Compte désactivé lève ValueError
def test_consulter_solde_inactif():
    compte = {'numero':'001','titulaire':'Bob','solde':Decimal('0'),'actif':False}
    with pytest.raises(ValueError) as exc:
        consulter_solde(compte)
    assert 'Le compte est désactivé' in str(exc.value)


# Objectif (consulter_solde): Absence de la clé 'solde' lève ValueError
def test_consulter_solde_missing_solde():
    compte = {'numero':'001','titulaire':'Bob','actif':True}
    with pytest.raises(ValueError) as exc:
        consulter_solde(compte)
    assert 'Solde introuvable' in str(exc.value)


# Objectif (consulter_solde): Objet non-dict lève ValueError
def test_consulter_solde_invalid_input():
    with pytest.raises(ValueError) as exc:
        consulter_solde('not a dict')
    assert 'Compte invalide' in str(exc.value)
