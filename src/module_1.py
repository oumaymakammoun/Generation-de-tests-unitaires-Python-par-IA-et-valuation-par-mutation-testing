"""Module de calcul de remises, TVA et frais de livraison pour un panier."""

from __future__ import annotations


def calculer_remise(prix: float, quantite: int) -> float:
    """Calcule le montant total après remise selon la quantité commandée.

    Règles métier :
    - ``prix`` doit être strictement positif (> 0).
    - ``quantite`` doit être un entier supérieur ou égal à 1.
    - Si ``quantite >= 50`` : remise de 20 % (facteur 0.8).
    - Si ``10 <= quantite < 50`` : remise de 10 % (facteur 0.9).
    - Sinon : aucune remise.
    """
    if prix <= 0:
        raise ValueError("Le prix unitaire doit être strictement positif.")
    if isinstance(quantite, bool) or not isinstance(quantite, int) or quantite < 1:
        raise ValueError("La quantité doit être un entier supérieur ou égal à 1.")

    total = prix * quantite
    if quantite >= 50:
        return round(total * 0.8, 2)
    if quantite >= 10:
        return round(total * 0.9, 2)
    return round(total, 2)


def appliquer_code_promo(montant: float, code: str | None) -> float:
    """Applique un code promotionnel sur un montant déjà remisé.

    Codes supportés (insensibles à la casse et aux espaces) :
    - ``BIENVENUE10`` : -10 % si montant >= 50.0
    - ``VIP20`` : -20 % si montant >= 100.0
    - ``FIXE5`` : -5.0 € si montant >= 25.0
    - ``None`` ou chaîne vide : aucune réduction.
    Lève ``ValueError`` si le montant est négatif ou si le code est inconnu.
    """
    if montant < 0:
        raise ValueError("Le montant ne peut pas être négatif.")
    if code is None or not code.strip():
        return round(montant, 2)

    normalise = code.strip().upper()
    if normalise == "BIENVENUE10":
        return round(montant * 0.9, 2) if montant >= 50.0 else round(montant, 2)
    if normalise == "VIP20":
        return round(montant * 0.8, 2) if montant >= 100.0 else round(montant, 2)
    if normalise == "FIXE5":
        return round(montant - 5.0, 2) if montant >= 25.0 else round(montant, 2)
    raise ValueError(f"Code promo inconnu : {code}")


def calculer_frais_port(montant_ht: float, express: bool = False) -> float:
    """Calcule les frais de livraison à partir du montant hors taxes.

    - Livraison standard offerte à partir de 100.0 € (sinon 6.90 €).
    - Livraison express : 12.90 € si montant < 150.0 €, sinon 4.90 €.
    """
    if montant_ht < 0:
        raise ValueError("Le montant HT ne peut pas être négatif.")
    if express:
        return 4.90 if montant_ht >= 150.0 else 12.90
    if montant_ht >= 100.0:
        return 0.0
    return 6.90


def calculer_total_ttc(
    prix: float,
    quantite: int,
    taux_tva: float = 0.20,
    code_promo: str | None = None,
    express: bool = False,
) -> float:
    """Calcule le montant final TTC incluant remise, code promo, TVA et port."""
    if not (0.0 <= taux_tva <= 1.0):
        raise ValueError("Le taux de TVA doit être compris entre 0 et 1.")
    sous_total = calculer_remise(prix, quantite)
    apres_promo = appliquer_code_promo(sous_total, code_promo)
    frais_port = calculer_frais_port(apres_promo, express=express)
    total_ttc = apres_promo * (1.0 + taux_tva) + frais_port
    return round(total_ttc, 2)
