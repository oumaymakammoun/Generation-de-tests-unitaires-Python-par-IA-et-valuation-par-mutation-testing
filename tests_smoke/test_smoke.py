"""Tests de fumée (Semaine 1) : 1 test minimal par module pour valider pytest-cov et mutmut."""

from decimal import Decimal

from src.comptes import consulter_solde, creer_compte, deposer
from src.module_1 import calculer_remise, calculer_total_ttc
from src.module_2 import ajouter_stock, evaluer_statut_stock
from src.notes import calculer_moyenne_ponderee, determiner_mention


def test_smoke_module_1() -> None:
    """Test de fumée sur src/module_1.py."""
    assert calculer_remise(10.0, 10) == 90.0
    assert calculer_total_ttc(10.0, 1) == 18.9


def test_smoke_comptes() -> None:
    """Test de fumée sur src/comptes.py."""
    compte = creer_compte("001", "Alice", 100)
    deposer(compte, 25)
    assert consulter_solde(compte) == Decimal("125.00")


def test_smoke_module_2() -> None:
    """Test de fumée sur src/module_2.py."""
    inventaire: dict[str, int] = {}
    ajouter_stock(inventaire, "sku-1", 12)
    assert evaluer_statut_stock(inventaire["SKU-1"]) == "NORMAL"


def test_smoke_notes() -> None:
    """Test de fumée sur src/notes.py."""
    moy = calculer_moyenne_ponderee([12.0, 16.0], [1.0, 1.0])
    assert moy == 14.0
    assert determiner_mention(moy) == "Bien"
