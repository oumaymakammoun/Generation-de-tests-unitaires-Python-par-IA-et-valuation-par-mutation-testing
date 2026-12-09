"""Tests générés automatiquement pour src/comptes.py (G-v1, run 2)."""

import pytest
from src.comptes import creer_compte, activer_compte, desactiver_compte, consulter_solde


# Objectif (creer_compte): Vérifie la création d'un compte valide avec solde par défaut
def test_creer_compte_success():
    compte = creer_compte('12345', 'Alice')
    assert isinstance(compte, dict)
    assert compte['numero'] == '12345'
    assert compte['titulaire'] == 'Alice'
    assert compte['solde'] == 0
    assert compte['actif'] is True


# Objectif (creer_compte): Vérifie que le solde initial est correctement converti en Decimal
def test_creer_compte_with_initial_balance():
    compte = creer_compte('001', 'Bob', 123.45)
    from decimal import Decimal
    assert compte['solde'] == Decimal('123.45')


# Objectif (creer_compte): Lève ValueError quand le numéro est vide ou non‑string
def test_creer_compte_invalid_numero():
    with pytest.raises(ValueError) as exc:
        creer_compte('', 'Charlie')
    assert 'Le numéro de compte est obligatoire' in str(exc.value)
    with pytest.raises(ValueError):
        creer_compte(123, 'Charlie')


# Objectif (creer_compte): Lève ValueError quand le nom du titulaire est vide ou non‑string
def test_creer_compte_invalid_titulaire():
    with pytest.raises(ValueError) as exc:
        creer_compte('A1', '')
    assert 'Le nom du titulaire est obligatoire' in str(exc.value)
    with pytest.raises(ValueError):
        creer_compte('A1', None)


# Objectif (creer_compte): Lève ValueError si le solde initial n'est pas convertible en nombre
def test_creer_compte_invalid_solde_type():
    with pytest.raises(ValueError) as exc:
        creer_compte('B2', 'David', 'not-a-number')
    assert 'Le solde initial doit être un nombre valide' in str(exc.value)


# Objectif (creer_compte): Lève ValueError quand le solde initial est négatif
def test_creer_compte_negative_solde():
    with pytest.raises(ValueError) as exc:
        creer_compte('C3', 'Eve', -10)
    assert 'Le solde initial doit être positif ou nul' in str(exc.value)


# Objectif (activer_compte): Active un compte désactivé
def test_activer_compte_success():
    compte = {'numero':'D4','titulaire':'Frank','solde':0,'actif':False}
    activer_compte(compte)
    assert compte['actif'] is True


# Objectif (desactiver_compte): Désactive un compte actif
def test_desactiver_compte_success():
    compte = {'numero':'E5','titulaire':'Grace','solde':0,'actif':True}
    desactiver_compte(compte)
    assert compte['actif'] is False


# Objectif (consulter_solde): Retourne le solde d'un compte actif
def test_consulter_solde_success():
    from decimal import Decimal
    compte = {'numero':'F6','titulaire':'Heidi','solde':Decimal('250.00'),'actif':True}
    assert consulter_solde(compte) == Decimal('250.00')


# Objectif (consulter_solde): Lève ValueError si le compte est désactivé
def test_consulter_solde_inactive():
    compte = {'numero':'G7','titulaire':'Ivan','solde':0,'actif':False}
    with pytest.raises(ValueError) as exc:
        consulter_solde(compte)
    assert 'Le compte est désactivé' in str(exc.value)


# Objectif (consulter_solde): Lève ValueError quand la clé 'solde' est absente
def test_consulter_solde_missing_key():
    compte = {'numero':'H8','titulaire':'Judy','actif':True}
    with pytest.raises(ValueError) as exc:
        consulter_solde(compte)
    assert 'Solde introuvable' in str(exc.value)


# Objectif (activer_compte): Lève ValueError si l'objet passé n'est pas un dict valide
def test_activer_compte_invalid_input():
    with pytest.raises(ValueError) as exc:
        activer_compte(None)
    assert 'Compte invalide' in str(exc.value)
    with pytest.raises(ValueError):
        activer_compte({'numero':'I9'})


# Objectif (desactiver_compte): Lève ValueError si l'objet passé n'est pas un dict valide
def test_desactiver_compte_invalid_input():
    with pytest.raises(ValueError) as exc:
        desactiver_compte('not-a-dict')
    assert 'Compte invalide' in str(exc.value)
    with pytest.raises(ValueError):
        desactiver_compte({'actif':True})
