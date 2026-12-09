"""Module de gestion de comptes bancaires avec précision décimale."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any


def _to_decimal(valeur: Any, message_erreur: str) -> Decimal:
    """Convertit une valeur numérique en Decimal fini, sinon lève ValueError."""
    if isinstance(valeur, bool):
        raise ValueError(message_erreur)
    try:
        montant = Decimal(str(valeur))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(message_erreur) from exc
    if not montant.is_finite():
        raise ValueError(message_erreur)
    return montant


def creer_compte(
    numero: str,
    titulaire: str,
    solde_initial: float | int | str | Decimal = 0,
) -> dict[str, Any]:
    """Crée un compte bancaire actif avec un numéro, un titulaire et un solde >= 0.

    Les espaces autour de ``numero`` et ``titulaire`` sont supprimés.
    Le solde est stocké en ``Decimal`` avec 2 décimales.
    """
    num = numero.strip() if isinstance(numero, str) else ""
    nom = titulaire.strip() if isinstance(titulaire, str) else ""
    if not num:
        raise ValueError("Le numéro de compte ne peut pas être vide.")
    if not nom:
        raise ValueError("Le nom du titulaire ne peut pas être vide.")

    solde = _to_decimal(solde_initial, "Le solde initial doit être un nombre valide.")
    if not solde.is_finite() or solde < 0:
        raise ValueError("Le solde initial doit être positif ou nul.")

    return {
        "numero": num,
        "titulaire": nom,
        "solde": solde.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) if solde != solde.normalize() else solde,
        "actif": True,
    }


def activer_compte(compte: dict[str, Any]) -> dict[str, Any]:
    """Active un compte bancaire et le retourne."""
    compte["actif"] = True
    return compte


def desactiver_compte(compte: dict[str, Any]) -> dict[str, Any]:
    """Désactive un compte bancaire et le retourne."""
    compte["actif"] = False
    return compte


def consulter_solde(compte: dict[str, Any]) -> Decimal:
    """Retourne le solde d'un compte actif ; lève ValueError si le compte est désactivé."""
    if not compte.get("actif", False):
        raise ValueError("Impossible de consulter le solde d'un compte désactivé.")
    return compte["solde"]


def deposer(compte: dict[str, Any], montant: float | int | str | Decimal) -> Decimal:
    """Dépose un montant strictement positif sur un compte actif et retourne le nouveau solde."""
    if not compte.get("actif", False):
        raise ValueError("Impossible de déposer sur un compte désactivé.")
    valeur = _to_decimal(montant, "Le montant du dépôt doit être un nombre valide.")
    if valeur <= 0:
        raise ValueError("Le montant du dépôt doit être strictement positif.")
    compte["solde"] = (compte["solde"] + valeur).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return compte["solde"]


def retirer(compte: dict[str, Any], montant: float | int | str | Decimal) -> Decimal:
    """Retire un montant strictement positif d'un compte actif si le solde est suffisant."""
    if not compte.get("actif", False):
        raise ValueError("Impossible de retirer d'un compte désactivé.")
    valeur = _to_decimal(montant, "Le montant du retrait doit être un nombre valide.")
    if valeur <= 0:
        raise ValueError("Le montant du retrait doit être strictement positif.")
    if valeur > compte["solde"]:
        raise ValueError("Solde insuffisant pour effectuer ce retrait.")
    compte["solde"] = (compte["solde"] - valeur).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return compte["solde"]


def transferer(
    source: dict[str, Any],
    destination: dict[str, Any],
    montant: float | int | str | Decimal,
) -> tuple[Decimal, Decimal]:
    """Transfère un montant d'un compte actif vers un autre compte actif."""
    if source.get("numero") == destination.get("numero"):
        raise ValueError("Les comptes source et destination doivent être distincts.")
    if not source.get("actif", False) or not destination.get("actif", False):
        raise ValueError("Les deux comptes doivent être actifs pour un transfert.")
    nouveau_solde_src = retirer(source, montant)
    nouveau_solde_dst = deposer(destination, montant)
    return nouveau_solde_src, nouveau_solde_dst
