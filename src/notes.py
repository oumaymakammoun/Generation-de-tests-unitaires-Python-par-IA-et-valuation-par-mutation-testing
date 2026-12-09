"""Module d'évaluation académique : calcul de moyennes, mentions et validation d'UE."""

from __future__ import annotations

from typing import Sequence


def valider_note(note: float) -> float:
    """Vérifie qu'une note est comprise entre 0.0 et 20.0 inclus."""
    if isinstance(note, bool) or not isinstance(note, (int, float)):
        raise TypeError("La note doit être un nombre.")
    if note < 0.0 or note > 20.0:
        raise ValueError("La note doit être comprise entre 0 et 20.")
    return float(note)


def calculer_moyenne_ponderee(notes: Sequence[float], coefficients: Sequence[float]) -> float:
    """Calcule la moyenne pondérée arrondie à 2 décimales.

    Lève ``ValueError`` si les listes sont vides, de longueurs différentes,
    ou si la somme des coefficients est nulle ou négative.
    """
    if not notes or len(notes) != len(coefficients):
        raise ValueError("Les listes de notes et de coefficients doivent être non vides et de même taille.")

    somme_ponderee = 0.0
    somme_coeffs = 0.0
    for note, coeff in zip(notes, coefficients):
        n = valider_note(note)
        if isinstance(coeff, bool) or coeff < 0:
            raise ValueError("Chaque coefficient doit être positif ou nul.")
        somme_ponderee += n * coeff
        somme_coeffs += coeff

    if somme_coeffs <= 0:
        raise ValueError("La somme des coefficients doit être strictement positive.")
    return round(somme_ponderee / somme_coeffs, 2)


def determiner_mention(moyenne: float) -> str:
    """Attribue la mention officielle à partir d'une moyenne sur 20.

    - ``< 10`` : ``"Ajourné"``
    - ``[10, 12[`` : ``"Passable"``
    - ``[12, 14[`` : ``"Assez bien"``
    - ``[14, 16[`` : ``"Bien"``
    - ``>= 16`` : ``"Très bien"``
    """
    m = valider_note(moyenne)
    if m < 10.0:
        return "Ajourné"
    if m < 12.0:
        return "Passable"
    if m < 14.0:
        return "Assez bien"
    if m < 16.0:
        return "Bien"
    return "Très bien"


def verifier_admission(
    moyenne_generale: float,
    notes_ue: Sequence[float],
    seuil_eliminatoire: float = 7.0,
) -> tuple[bool, str]:
    """Vérifie l'admission d'un étudiant selon sa moyenne et ses notes d'UE.

    Un étudiant est admis si :
    1. Aucune note d'UE n'est strictement inférieure à ``seuil_eliminatoire``.
    2. Sa ``moyenne_generale`` est >= 10.0.
    Retourne ``(admis, motif)``.
    """
    moy = valider_note(moyenne_generale)
    seuil = valider_note(seuil_eliminatoire)
    if not notes_ue:
        raise ValueError("La liste des notes d'UE ne peut pas être vide.")

    for note in notes_ue:
        if valider_note(note) < seuil:
            return False, "Note éliminatoire détectée"

    if moy < 10.0:
        return False, "Moyenne insuffisante"
    return True, f"Admis ({determiner_mention(moy)})"
