"""Tests générés automatiquement pour src/notes.py (G-v1, run 1)."""

import pytest
from src.notes import valider_note, calculer_moyenne_ponderee, determiner_mention, verifier_admission


# Objectif (valider_note): Vérifie que les notes valides sont acceptées et retournées en float
def test_valider_note_valid():
    assert valider_note(15) == 15.0
    assert valider_note(0) == 0.0
    assert valider_note(20.0) == 20.0
    assert isinstance(valider_note(12.5), float)


# Objectif (valider_note): Vérifie que les types non numériques lèvent TypeError
def test_valider_note_type_error():
    with pytest.raises(TypeError):
        valider_note(True)
    with pytest.raises(TypeError):
        valider_note('12')
    with pytest.raises(TypeError):
        valider_note(None)


# Objectif (valider_note): Vérifie que les valeurs hors intervalle lèvent ValueError
def test_valider_note_value_error():
    with pytest.raises(ValueError):
        valider_note(-0.1)
    with pytest.raises(ValueError):
        valider_note(20.1)


# Objectif (calculer_moyenne_ponderee): Calcule correctement la moyenne pondérée simple
def test_calculer_moyenne_ponderee_basic():
    notes = [10, 15, 20]
    coeffs = [1, 2, 1]
    assert calculer_moyenne_ponderee(notes, coeffs) == 15.0


# Objectif (calculer_moyenne_ponderee): Lève ValueError quand les listes sont de tailles différentes ou vides
def test_calculer_moyenne_ponderee_invalid_lengths():
    with pytest.raises(ValueError):
        calculer_moyenne_ponderee([], [])
    with pytest.raises(ValueError):
        calculer_moyenne_ponderee([10, 12], [1])


# Objectif (calculer_moyenne_ponderee): Lève ValueError si un coefficient est négatif ou booléen
def test_calculer_moyenne_ponderee_negative_coeff():
    with pytest.raises(ValueError):
        calculer_moyenne_ponderee([10], [-1])
    with pytest.raises(ValueError):
        calculer_moyenne_ponderee([10], [True])


# Objectif (calculer_moyenne_ponderee): Lève ValueError quand la somme des coefficients est nulle
def test_calculer_moyenne_ponderee_zero_sum_coeff():
    with pytest.raises(ValueError):
        calculer_moyenne_ponderee([10, 12], [0, 0])


# Objectif (determiner_mention): Vérifie la mention retournée pour chaque intervalle de moyenne
def test_determiner_mention_boundaries():
    assert determiner_mention(9.9) == 'Ajourné'
    assert determiner_mention(10.0) == 'Passable'
    assert determiner_mention(11.9) == 'Passable'
    assert determiner_mention(12.0) == 'Assez bien'
    assert determiner_mention(13.9) == 'Assez bien'
    assert determiner_mention(14.0) == 'Bien'
    assert determiner_mention(15.9) == 'Bien'
    assert determiner_mention(16.0) == 'Très bien'
    assert determiner_mention(20.0) == 'Très bien'


# Objectif (verifier_admission): Retourne (True, ...) quand la moyenne et toutes les UE sont au-dessus du seuil
def test_verifier_admission_success():
    moy, notes = 13.5, [12, 14, 13]
    result = verifier_admission(moy, notes)
    assert result[0] is True
    assert 'Très bien' not in result[1]  # mention dépend de la moyenne
    assert result[1].startswith('Admis (')


# Objectif (verifier_admission): Détecte une note UE en dessous du seuil et retourne le bon message
def test_verifier_admission_eliminatory_note():
    moy, notes = 15, [8, 6, 9]
    admitted, msg = verifier_admission(moy, notes, seuil_eliminatoire=7)
    assert admitted is False
    assert msg == 'Note éliminatoire détectée'


# Objectif (verifier_admission): Retourne (False, 'Moyenne insuffisante') quand la moyenne est < 10 mais aucune note éliminatoire
def test_verifier_admission_moyenne_insuffisante():
    moy, notes = 9.5, [10, 11, 12]
    admitted, msg = verifier_admission(moy, notes)
    assert admitted is False
    assert msg == 'Moyenne insuffisante'


# Objectif (verifier_admission): Lève ValueError si la liste des notes d'UE est vide
def test_verifier_admission_empty_notes():
    with pytest.raises(ValueError):
        verifier_admission(12, [])
