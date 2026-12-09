"""Tests générés automatiquement pour src/module_2.py (G-v2, run 1)."""

import pytest
from src.module_2 import evaluer_statut_stock, ajouter_stock, prelever_stock, calculer_reapprovisionnement


# Objectif (evaluer_statut_stock): Cas nominal : quantité == 0 doit retourner 'RUPTURE'
def test_evaluer_statut_stock_rupture():
    assert evaluer_statut_stock(0) == "RUPTURE"


# Objectif (evaluer_statut_stock): Frontière : quantité == seuil_min doit retourner 'CRITIQUE'
def test_evaluer_statut_stock_critique_boundary():
    assert evaluer_statut_stock(5, seuil_min=5, seuil_max=100) == "CRITIQUE"


# Objectif (evaluer_statut_stock): Frontière : quantité == seuil_max doit retourner 'NORMAL'
def test_evaluer_statut_stock_normal_boundary():
    assert evaluer_statut_stock(100, seuil_min=5, seuil_max=100) == "NORMAL"


# Objectif (evaluer_statut_stock): Cas nominal : quantité > seuil_max doit retourner 'SURSTOCK'
def test_evaluer_statut_stock_surstock():
    assert evaluer_statut_stock(101, seuil_min=5, seuil_max=100) == "SURSTOCK"


# Objectif (evaluer_statut_stock): Erreur : quantité négative doit lever ValueError
def test_evaluer_statut_stock_invalid_quantity_negative():
    with pytest.raises(ValueError):
        evaluer_statut_stock(-1)


# Objectif (evaluer_statut_stock): Erreur : bool comme quantité doit lever ValueError
def test_evaluer_statut_stock_invalid_quantity_bool():
    with pytest.raises(ValueError):
        evaluer_statut_stock(True)


# Objectif (evaluer_statut_stock): Erreur : seuil_max <= seuil_min doit lever ValueError
def test_evaluer_statut_stock_invalid_seuils():
    with pytest.raises(ValueError):
        evaluer_statut_stock(10, seuil_min=10, seuil_max=5)


# Objectif (ajouter_stock): Cas nominal : ajoute quantité positive à SKU existant
def test_ajouter_stock_nominal():
    inventaire = {"ABC": 10}
    nouveau = ajouter_stock(inventaire, "ABC", 5)
    assert nouveau == 15
    assert inventaire["ABC"] == 15


# Objectif (ajouter_stock): Cas nominal : ajoute SKU absent crée l'entrée
def test_ajouter_stock_new_sku():
    inventaire = {}
    nouveau = ajouter_stock(inventaire, "xyz", 3)
    assert nouveau == 3
    assert inventaire["XYZ"] == 3


# Objectif (ajouter_stock): Vérifie normalisation du SKU (strip & upper)
def test_ajouter_stock_trim_and_upper():
    inventaire = {"ITEM": 2}
    ajouter_stock(inventaire, "  item  ", 4)
    assert inventaire["ITEM"] == 6


# Objectif (ajouter_stock): Erreur : quantité <= 0 doit lever ValueError
def test_ajouter_stock_invalid_quantity_zero():
    inventaire = {}
    with pytest.raises(ValueError):
        ajouter_stock(inventaire, "A1", 0)


# Objectif (ajouter_stock): Erreur : bool comme quantité doit lever ValueError
def test_ajouter_stock_invalid_quantity_bool():
    inventaire = {}
    with pytest.raises(ValueError):
        ajouter_stock(inventaire, "A1", False)


# Objectif (ajouter_stock): Erreur : SKU vide après strip doit lever ValueError
def test_ajouter_stock_empty_sku():
    inventaire = {}
    with pytest.raises(ValueError):
        ajouter_stock(inventaire, "   ", 5)


# Objectif (prelever_stock): Cas nominal : prélève quantité disponible
def test_prelever_stock_nominal():
    inventaire = {"SKU": 10}
    restant = prelever_stock(inventaire, "sku", 4)
    assert restant == 6
    assert inventaire["SKU"] == 6


# Objectif (prelever_stock): Erreur : quantité demandée > stock disponible doit lever ValueError
def test_prelever_stock_insufficient():
    inventaire = {"ITEM": 3}
    with pytest.raises(ValueError):
        prelever_stock(inventaire, "ITEM", 5)


# Objectif (prelever_stock): Erreur : SKU absent doit lever KeyError
def test_prelever_stock_missing_sku():
    inventaire = {"A": 1}
    with pytest.raises(KeyError):
        prelever_stock(inventaire, "B", 1)


# Objectif (prelever_stock): Erreur : quantité négative doit lever ValueError
def test_prelever_stock_invalid_quantity_negative():
    inventaire = {"X": 5}
    with pytest.raises(ValueError):
        prelever_stock(inventaire, "X", -2)


# Objectif (prelever_stock): Erreur : bool comme quantité doit lever ValueError
def test_prelever_stock_invalid_quantity_bool():
    inventaire = {"X": 5}
    with pytest.raises(ValueError):
        prelever_stock(inventaire, "X", True)


# Objectif (calculer_reapprovisionnement): Cas nominal : retourne commandes pour SKU en rupture ou critique
def test_calculer_reapprovisionnement_nominal():
    inventaire = {"A": 0, "B": 3, "C": 6, "D": 10}
    result = calculer_reapprovisionnement(inventaire, seuil_min=5, cible_stock=20)
    assert result == {"A": 20, "B": 17}
    # C et D sont au-dessus du seuil_min, donc pas de commande


# Objectif (calculer_reapprovisionnement): Frontière : aucun SKU ne nécessite réapprovisionnement -> dict vide
def test_calculer_reapprovisionnement_no_reorder():
    inventaire = {"X": 6, "Y": 15}
    result = calculer_reapprovisionnement(inventaire, seuil_min=5, cible_stock=20)
    assert result == {}


# Objectif (calculer_reapprovisionnement): Erreur : seuil_min négatif doit lever ValueError
def test_calculer_reapprovisionnement_invalid_seuil_min_negative():
    with pytest.raises(ValueError):
        calculer_reapprovisionnement({"A": 1}, seuil_min=-1, cible_stock=10)


# Objectif (calculer_reapprovisionnement): Erreur : cible_stock <= seuil_min doit lever ValueError
def test_calculer_reapprovisionnement_invalid_cible_stock():
    with pytest.raises(ValueError):
        calculer_reapprovisionnement({"A": 1}, seuil_min=5, cible_stock=5)


# Objectif (calculer_reapprovisionnement): Erreur : stock négatif dans inventaire doit lever ValueError
def test_calculer_reapprovisionnement_negative_stock_in_inventory():
    inventaire = {"BAD": -3}
    with pytest.raises(ValueError):
        calculer_reapprovisionnement(inventaire, seuil_min=5, cible_stock=20)
