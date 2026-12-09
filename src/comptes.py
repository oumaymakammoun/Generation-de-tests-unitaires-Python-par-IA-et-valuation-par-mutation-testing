
"""
Module de gestion des comptes bancaires.

Responsabilités :
- Créer un compte bancaire.
- Activer et désactiver un compte.
- Consulter le solde d'un compte.
"""

from decimal import Decimal, InvalidOperation
from typing import Any


def creer_compte(
    numero: str,
    titulaire: str,
    solde_initial: float = 0
) -> dict[str, Any]:
    """Crée un compte bancaire avec un solde initial."""

    if not isinstance(numero, str) or not numero.strip():
        raise ValueError("Le numéro de compte est obligatoire.")

    if not isinstance(titulaire, str) or not titulaire.strip():
        raise ValueError("Le nom du titulaire est obligatoire.")

    try:
        solde = Decimal(str(solde_initial))
    except (InvalidOperation, ValueError):
        raise ValueError("Le solde initial doit être un nombre valide.")

    if not solde.is_finite() or solde < 0:
        raise ValueError("Le solde initial doit être positif ou nul.")

    return {
        "numero": numero.strip(),
        "titulaire": titulaire.strip(),
        "solde": solde,
        "actif": True
    }


def activer_compte(compte: dict[str, Any]) -> None:
    """Active un compte bancaire."""

    if not isinstance(compte, dict) or "actif" not in compte:
        raise ValueError("Compte invalide.")

    compte["actif"] = True


def desactiver_compte(compte: dict[str, Any]) -> None:
    """Désactive un compte bancaire."""

    if not isinstance(compte, dict) or "actif" not in compte:
        raise ValueError("Compte invalide.")

    compte["actif"] = False


def consulter_solde(compte: dict[str, Any]) -> Decimal:
    """Retourne le solde d'un compte actif."""

    if not isinstance(compte, dict):
        raise ValueError("Compte invalide.")

    if not compte.get("actif", False):
        raise ValueError("Le compte est désactivé.")

    if "solde" not in compte:
        raise ValueError("Solde introuvable.")

    return compte["solde"]
