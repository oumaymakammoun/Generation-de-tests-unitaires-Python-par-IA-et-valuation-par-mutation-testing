"""Tests générés automatiquement pour src/notes.py (G-v2, run 2)."""

import pytest
from src.notes import valider_note,calculer_moyenne_ponderee,determiner_mention,verifier_admission
from src.notes import calculer_moyenne_ponderee


# Objectif (valider_note): Vérifie que le passage d'un booléen lève TypeError
def test_valider_note_type_error():
    with pytest.raises(TypeError):
        valider_note(True)


# Objectif (valider_note): Vérifie que les notes <0 lèvent ValueError
def test_valider_note_value_error_low():
    with pytest.raises(ValueError):
        valider_note(-0.1)


# Objectif (valider_note): Vérifie que les notes >20 lèvent ValueError
def test_valider_note_value_error_high():
    with pytest.raises(ValueError):
        valider_note(20.1)


# Objectif (valider_note): Cas nominal, note valide retournée en float
def test_valider_note_nominal():
    assert valider_note(15)==15.0
    assert isinstance(valider_note(15),float)


# Objectif (calculer_moyenne_ponderee): Calcul moyen pondéré correct et arrondi à 2 décimales
def test_calculer_moyenne_ponderee_nominal():
    notes=[10,15]
    coeffs=[1,2]
    assert calculer_moyenne_ponderee(notes,coeffs)==13.33
    # vérifie arrondi
    notes2=[0,20]
    coeffs2=[1,1]
    assert calculer_moyenne_ponderee(notes2,coeffs2)==10.0


# Objectif (calculer_moyenne_ponderee): Liste vide lève ValueError
def test_calculer_moyenne_ponderee_empty_lists():
    with pytest.raises(ValueError):
        calculer_moyenne_ponderee([],[])


# Objectif (calculer_moyenne_ponderee): Longueurs différentes lèvent ValueError
def test_calculer_moyenne_ponderee_len_mismatch():
    with pytest.raises(ValueError):
        calculer_moyenne_ponderee([10,12],[1])


# Objectif (calculer_moyenne_ponderee): Coefficient négatif lève ValueError
def test_calculer_moyenne_ponderee_negative_coeff():
    with pytest.raises(ValueError):
        calculer_moyenne_ponderee([10],[ -1])


# Objectif (calculer_moyenne_ponderee): Somme des coefficients nulle lève ValueError
def test_calculer_moyenne_ponderee_zero_sum_coeff():
    with pytest.raises(ValueError):
        calculer_moyenne_ponderee([10,12],[0,0])


# Objectif (determiner_mention): Vérifie chaque frontière de mention
def test_determiner_mention_boundaries():
    assert determiner_mention(9.99)=="Ajourné"
    assert determiner_mention(10.0)=="Passable"
    assert determiner_mention(11.99)=="Passable"
    assert determiner_mention(12.0)=="Assez bien"
    assert determiner_mention(13.99)=="Assez bien"
    assert determiner_mention(14.0)=="Bien"
    assert determiner_mention(15.99)=="Bien"
    assert determiner_mention(16.0)=="Très bien"


# Objectif (verifier_admission): Cas nominal admis avec mention correcte
def test_verifier_admission_nominal_admitted():
    admitted, msg = verifier_admission(12.0,[8.0,9.0])
    assert admitted is True
    assert msg == "Admis (Assez bien)"


# Objectif (verifier_admission): Note en dessous du seuil éliminatoire renvoie False avec motif
def test_verifier_admission_eliminatory_note():
    admitted, msg = verifier_admission(14.0,[6.9,9.0])
    assert admitted is False
    assert msg=="Note éliminatoire détectée"


# Objectif (verifier_admission): Moyenne <10 renvoie False avec motif adéquat
def test_verifier_admission_moyenne_insuffisante():
    admitted, msg = verifier_admission(9.5,[8.0,9.0])
    assert admitted is False
    assert msg=="Moyenne insuffisante"


# Objectif (verifier_admission): Liste d'UE vide lève ValueError
def test_verifier_admission_empty_notes_ue():
    with pytest.raises(ValueError):
        verifier_admission(12.0,[])


# Objectif (verifier_admission): Seuil éliminatoire custom testé
def test_verifier_admission_custom_seuil():
    admitted, msg = verifier_admission(13.0,[7.5,9.0],seuil_eliminatoire=8.0)
    assert admitted is False
    assert msg=="Note éliminatoire détectée"

# Renforcement mutant cr_src.notes_7a281ffb (calculer_moyenne_ponderee): Vérifie que la fonction lève ValueError lorsque la liste des notes est plus courte que la liste des coefficients, ce qui est détecté par le code original mais pas par le mutant.
def test_calculer_moyenne_ponderee_len_mismatch_notes_shorter():
    with pytest.raises(ValueError):
        calculer_moyenne_ponderee([10], [1, 2])

# Renforcement mutant cr_src.notes_a8512ad0 (calculer_moyenne_ponderee): Vérifie que la fonction accepte deux listes de même longueur supérieure à 256 sans lever d'exception, ce qui fait échouer le mutant qui lève ValueError à cause de l'utilisation de 'is not' au lieu de '!='.
def test_calculer_moyenne_ponderee_large_equal_lengths():
    notes = [10.0] * 300
    coeffs = [1.0] * 300
    assert calculer_moyenne_ponderee(notes, coeffs) == 10.0
