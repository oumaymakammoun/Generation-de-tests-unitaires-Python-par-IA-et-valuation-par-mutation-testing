"""Tests générés automatiquement pour src/notes.py (G-v1, run 2)."""

import pytest
from src.notes import valider_note, calculer_moyenne_ponderee, determiner_mention, verifier_admission


# Objectif (valider_note): Vérifie que les entiers valides sont acceptés et convertis en float
def test_valider_note_valid_int():
    assert valider_note(15) == 15.0
    assert isinstance(valider_note(0), float)


# Objectif (valider_note): Vérifie que le booléen lève TypeError
def test_valider_note_invalid_type_bool():
    with pytest.raises(TypeError):
        valider_note(True)
    with pytest.raises(TypeError):
        valider_note(False)


# Objectif (valider_note): Vérifie que les valeurs hors [0,20] lèvent ValueError
def test_valider_note_out_of_range():
    for bad in (-1, 20.1, 100):
        with pytest.raises(ValueError):
            valider_note(bad)


# Objectif (calculer_moyenne_ponderee): Calcule correctement la moyenne pondérée et arrondit à 2 décimales
def test_calculer_moyenne_ponderee_basic():
    notes=[12,14,16]
    coeffs=[1,2,1]
    assert calculer_moyenne_ponderee(notes,coeffs)==14.0


# Objectif (calculer_moyenne_ponderee): Lève ValueError si les listes ont des tailles différentes
def test_calculer_moyenne_ponderee_mismatched_lengths():
    with pytest.raises(ValueError):
        calculer_moyenne_ponderee([10,12],[1])


# Objectif (calculer_moyenne_ponderee): Lève ValueError lorsqu'un coefficient est négatif
def test_calculer_moyenne_ponderee_negative_coeff():
    with pytest.raises(ValueError):
        calculer_moyenne_ponderee([10,12],[1,-1])


# Objectif (determiner_mention): Teste les seuils de mention aux limites
@pytest.mark.parametrize('moyenne,expected',[
    (9.99,'Ajourné'),
    (10.0,'Passable'),
    (11.99,'Passable'),
    (12.0,'Assez bien'),
    (13.99,'Assez bien'),
    (14.0,'Bien'),
    (15.99,'Bien'),
    (16.0,'Très bien'),
    (20.0,'Très bien')
])
def test_determiner_mention_boundaries(moyenne,expected):
    assert determiner_mention(moyenne)==expected


# Objectif (verifier_admission): Retourne (True, ...) quand toutes les conditions sont satisfaites
def test_verifier_admission_success():
    result=verifier_admission(13.5,[12,14,15])
    assert result[0] is True
    assert 'Très bien' in result[1]


# Objectif (verifier_admission): Détecte une note éliminatoire et renvoie le bon message
def test_verifier_admission_eliminatory_note():
    admitted, msg = verifier_admission(14.0,[6.5,12,13],seuil_eliminatoire=7.0)
    assert admitted is False
    assert msg=='Note éliminatoire détectée'


# Objectif (verifier_admission): Lève ValueError si la liste des notes d'UE est vide
def test_verifier_admission_empty_notes_ue():
    with pytest.raises(ValueError):
        verifier_admission(12.0,[])
