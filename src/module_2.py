"""Module de gestion de stock et de réapprovisionnement d'un entrepôt."""

from __future__ import annotations

from typing import Literal


StatutStock = Literal["RUPTURE", "CRITIQUE", "NORMAL", "SURSTOCK"]


def evaluer_statut_stock(quantite: int, seuil_min: int = 5, seuil_max: int = 100) -> StatutStock:
    """Détermine le statut d'un article en stock selon ses seuils.

    - ``quantite == 0`` -> ``"RUPTURE"``
    - ``0 < quantite <= seuil_min`` -> ``"CRITIQUE"``
    - ``seuil_min < quantite <= seuil_max`` -> ``"NORMAL"``
    - ``quantite > seuil_max`` -> ``"SURSTOCK"``
    """
    if isinstance(quantite, bool) or not isinstance(quantite, int) or quantite < 0:
        raise ValueError("La quantité en stock doit être un entier positif ou nul.")
    if seuil_min < 0 or seuil_max <= seuil_min:
        raise ValueError("Les seuils doivent vérifier 0 <= seuil_min < seuil_max.")

    if quantite == 0:
        return "RUPTURE"
    if quantite <= seuil_min:
        return "CRITIQUE"
    if quantite <= seuil_max:
        return "NORMAL"
    return "SURSTOCK"


def ajouter_stock(inventaire: dict[str, int], sku: str, quantite: int) -> int:
    """Ajoute ``quantite`` (> 0) unités au SKU donné et retourne le nouveau stock."""
    cle = sku.strip().upper()
    if not cle:
        raise ValueError("Le code SKU ne peut pas être vide.")
    if isinstance(quantite, bool) or not isinstance(quantite, int) or quantite <= 0:
        raise ValueError("La quantité ajoutée doit être un entier strictement positif.")

    courant = inventaire.get(cle, 0)
    inventaire[cle] = courant + quantite
    return inventaire[cle]


def prelever_stock(inventaire: dict[str, int], sku: str, quantite: int) -> int:
    """Prélève ``quantite`` (> 0) unités du SKU si le stock disponible est suffisant."""
    cle = sku.strip().upper()
    if cle not in inventaire:
        raise KeyError(f"SKU introuvable dans l'inventaire : {cle}")
    if isinstance(quantite, bool) or not isinstance(quantite, int) or quantite <= 0:
        raise ValueError("La quantité prélevée doit être un entier strictement positif.")
    if quantite > inventaire[cle]:
        raise ValueError(f"Stock insuffisant pour {cle} : disponible={inventaire[cle]}, demandé={quantite}")

    inventaire[cle] -= quantite
    return inventaire[cle]


def calculer_reapprovisionnement(
    inventaire: dict[str, int],
    seuil_min: int = 5,
    cible_stock: int = 20,
) -> dict[str, int]:
    """Retourne les quantités à commander pour les SKU en rupture ou en seuil critique."""
    if seuil_min < 0 or cible_stock <= seuil_min:
        raise ValueError("cible_stock doit être strictement supérieur à seuil_min (>= 0).")

    commandes: dict[str, int] = {}
    for sku, qte in inventaire.items():
        if qte < 0:
            raise ValueError(f"Stock négatif invalide pour {sku}: {qte}")
        if qte <= seuil_min:
            commandes[sku] = cible_stock - qte
    return commandes
