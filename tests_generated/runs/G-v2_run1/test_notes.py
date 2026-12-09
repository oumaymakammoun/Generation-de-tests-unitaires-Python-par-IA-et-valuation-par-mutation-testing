"""Tests générés automatiquement pour src/notes.py (G-v2, run 1)."""

import pytest
from src.notes import valider_note, calculer_moyenne_ponderee, determiner_mention, verifier_admission


# Objectif (valider_note): Cas nominal avec note valide
def test_valider_note_nominal():
    assert valider_note(15.5) == 15.5


# Objectif (valider_note): Valeur limite inférieure (0)
def test_valider_note_boundary_low():
    assert valider_note(0) == 0.0


# Objectif (valider_note): Valeur limite supérieure (20)
def test_valider_note_boundary_high():
    assert valider_note(20) == 20.0


# Objectif (valider_note): TypeError lorsqu'un booléen est passé
def test_valider_note_type_error_bool():
    with pytest.raises(TypeError):
        valider_note(True)


# Objectif (valider_note): ValueError pour note < 0
def test_valider_note_value_error_negative():
    with pytest.raises(ValueError):
        valider_note(-0.1)


# Objectif (valider_note): ValueError pour note > 20
def test_valider_note_value_error_above():
    with pytest.raises(ValueError):
        valider_note(20.01)


# Objectif (calculer_moyenne_ponderee): Calcul nominal avec coefficients simples
def test_calculer_moyenne_ponderee_nominal():
    notes=[10,15,20]
    coeffs=[1,2,1]
    assert calculer_moyenne_ponderee(notes,coeffs)==15.0


# Objectif (calculer_moyenne_ponderee): Arrondi à deux décimales
def test_calculer_moyenne_ponderee_rounding():
    notes=[12.345, 17.891]
    coeffs=[1,1]
    # moyenne exacte = 15.118, arrondie à 15.12
    assert calculer_moyenne_ponderee(notes,coeffs)==15.12


# Objectif (calculer_moyenne_ponderee): ValueError quand listes vides
def test_calculer_moyenne_ponderee_empty_lists():
    with pytest.raises(ValueError):
        calculer_moyenne_ponderee([], [])


# Objectif (calculer_moyenne_ponderee): ValueError quand longueurs différentes
def test_calculer_moyenne_ponderee_len_mismatch():
    with pytest.raises(ValueError):
        calculer_moyenne_ponderee([10,12], [1])


# Objectif (calculer_moyenne_ponderee): ValueError quand somme des coefficients = 0
def test_calculer_moyenne_ponderee_zero_coeff_sum():
    with pytest.raises(ValueError):
        calculer_moyenne_ponderee([10,12], [0,0])


# Objectif (calculer_moyenne_ponderee): ValueError pour coefficient négatif
def test_calculer_moyenne_ponderee_negative_coeff():
    with pytest.raises(ValueError):
        calculer_moyenne_ponderee([10], [-1])


# Objectif (determiner_mention): Mention Ajourné pour moyenne < 10
def test_determiner_mention_ajourne():
    assert determiner_mention(9.99) == "Ajourné"


# Objectif (determiner_mention): Mention Passable à partir de 10 inclus jusqu'à <12
def test_determiner_mention_passable_boundary():
    assert determiner_mention(10.0) == "Passable"
    assert determiner_mention(11.99) == "Passable"


# Objectif (determiner_mention): Mention Assez bien à partir de 12 inclus jusqu'à <14
def test_determiner_mention_assez_bien_boundary():
    assert determiner_mention(12.0) == "Assez bien"
    assert determiner_mention(13.99) == "Assez bien"


# Objectif (determiner_mention): Mention Bien à partir de 14 inclus jusqu'à <16
def test_determiner_mention_bien_boundary():
    assert determiner_mention(14.0) == "Bien"
    assert determiner_mention(15.99) == "Bien"


# Objectif (determiner_mention): Mention Très bien pour moyenne >= 16
def test_determiner_mention_tres_bien_boundary():
    assert determiner_mention(16.0) == "Très bien"
    assert determiner_mention(20.0) == "Très bien"


# Objectif (verifier_admission): Étudiant admis quand moyenne >=10 et aucune UE éliminatoire
def test_verifier_admission_nominal_admis():
    admis, motif = verifier_admission(12.5, [8,9,10])
    assert admis is True
    assert "Admis" in motif
    assert "Très bien" not in motif  # moyenne 12.5 => Passable
    assert "Passable" in motif


# Objectif (verifier_admission): Rejet lorsqu'une note d'UE < seuil éliminatoire
def test_verifier_admission_note_eliminatoire():
    admis, motif = verifier_admission(14.0, [7.5, 9, 10])
    assert admis is False
    assert motif == "Note éliminatoire détectée"


# Objectif (verifier_admission): Rejet quand moyenne < 10 même si UE ok
def test_verifier_admission_moyenne_insuffisante():
    admis, motif = verifier_admission(9.9, [10,10,10])
    assert admis is False
    assert motif == "Moyenne insuffisante"


# Objectif (verifier_admission): ValueError quand liste des notes d'UE vide
def test_verifier_admission_empty_notes_ue():
    with pytest.raises(ValueError):
        verifier_admission(12.0, [])


# Objectif (verifier_admission): Seuil éliminatoire personnalisable
def test_verifier_admission_custom_seuil():
    admis, motif = verifier_admission(13.0, [7.9,8.5], seuil_eliminatoire=8.0)
    assert admis is False
    assert motif == "Note éliminatoire détectée"
