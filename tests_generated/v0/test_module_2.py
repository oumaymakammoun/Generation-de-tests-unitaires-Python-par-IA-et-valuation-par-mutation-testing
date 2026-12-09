"""Tests générés automatiquement pour src/module_2.py (G-v2, run 2)."""

import pytest
from src.module_2 import evaluer_statut_stock, ajouter_stock, prelever_stock, calculer_reapprovisionnement


# Objectif (evaluer_statut_stock): Cas nominal : quantité 0 doit retourner 'RUPTURE'
def test_evaluer_statut_stock_rupture():
    assert evaluer_statut_stock(0) == "RUPTURE"


# Objectif (evaluer_statut_stock): Frontière : quantité égale à seuil_min doit retourner 'CRITIQUE'
def test_evaluer_statut_stock_critique_seuil_min():
    assert evaluer_statut_stock(5, seuil_min=5, seuil_max=100) == "CRITIQUE"


# Objectif (evaluer_statut_stock): Frontière : quantité = seuil_min+1 doit retourner 'NORMAL'
def test_evaluer_statut_stock_normal_seuil_min_plus_one():
    assert evaluer_statut_stock(6, seuil_min=5, seuil_max=100) == "NORMAL"


# Objectif (evaluer_statut_stock): Frontière : quantité égale à seuil_max doit retourner 'NORMAL'
def test_evaluer_statut_stock_normal_seuil_max():
    assert evaluer_statut_stock(100, seuil_min=5, seuil_max=100) == "NORMAL"


# Objectif (evaluer_statut_stock): Frontière : quantité > seuil_max doit retourner 'SURSTOCK'
def test_evaluer_statut_stock_surstock_seuil_max_plus_one():
    assert evaluer_statut_stock(101, seuil_min=5, seuil_max=100) == "SURSTOCK"


# Objectif (evaluer_statut_stock): Erreur : quantité négative doit lever ValueError
def test_evaluer_statut_stock_invalid_negative_quantity():
    with pytest.raises(ValueError):
        evaluer_statut_stock(-1)


# Objectif (evaluer_statut_stock): Erreur : bool comme quantité doit lever ValueError
def test_evaluer_statut_stock_invalid_bool_quantity():
    with pytest.raises(ValueError):
        evaluer_statut_stock(True)


# Objectif (evaluer_statut_stock): Erreur : seuil_min négatif ou seuil_max <= seuil_min doit lever ValueError
def test_evaluer_statut_stock_invalid_seuils():
    with pytest.raises(ValueError):
        evaluer_statut_stock(10, seuil_min=-1, seuil_max=5)
    with pytest.raises(ValueError):
        evaluer_statut_stock(10, seuil_min=5, seuil_max=5)


# Objectif (ajouter_stock): Cas nominal : ajout d'un nouveau SKU crée l'entrée et retourne le stock
def test_ajouter_stock_new_sku():
    inventaire = {}
    res = ajouter_stock(inventaire, " abc123 ", 10)
    assert res == 10
    assert inventaire == {"ABC123": 10}


# Objectif (ajouter_stock): Cas nominal : ajout à un SKU existant incrémente correctement le stock
def test_ajouter_stock_existing_sku():
    inventaire = {"SKU1": 5}
    res = ajouter_stock(inventaire, "sku1", 7)
    assert res == 12
    assert inventaire["SKU1"] == 12


# Objectif (ajouter_stock): Erreur : SKU vide (après strip) doit lever ValueError
def test_ajouter_stock_invalid_empty_sku():
    inventaire = {}
    with pytest.raises(ValueError):
        ajouter_stock(inventaire, "   ", 5)


# Objectif (ajouter_stock): Erreur : quantité <= 0 doit lever ValueError
def test_ajouter_stock_invalid_quantity_zero():
    inventaire = {}
    with pytest.raises(ValueError):
        ajouter_stock(inventaire, "SKU", 0)


# Objectif (ajouter_stock): Erreur : bool comme quantité doit lever ValueError
def test_ajouter_stock_invalid_quantity_bool():
    inventaire = {}
    with pytest.raises(ValueError):
        ajouter_stock(inventaire, "SKU", True)


# Objectif (prelever_stock): Cas nominal : prélèvement réduit le stock et retourne la nouvelle quantité
def test_prelever_stock_success():
    inventaire = {"ITEM": 15}
    res = prelever_stock(inventaire, " item ", 5)
    assert res == 10
    assert inventaire["ITEM"] == 10


# Objectif (prelever_stock): Erreur : SKU absent doit lever KeyError
def test_prelever_stock_key_error_missing_sku():
    inventaire = {"A": 1}
    with pytest.raises(KeyError):
        prelever_stock(inventaire, "B", 1)


# Objectif (prelever_stock): Erreur : quantité demandée supérieure au stock disponible doit lever ValueError
def test_prelever_stock_insufficient_quantity():
    inventaire = {"X": 3}
    with pytest.raises(ValueError):
        prelever_stock(inventaire, "X", 5)


# Objectif (prelever_stock): Erreur : quantité négative ou bool doit lever ValueError
def test_prelever_stock_invalid_quantity_negative():
    inventaire = {"Y": 10}
    with pytest.raises(ValueError):
        prelever_stock(inventaire, "Y", -2)
    with pytest.raises(ValueError):
        prelever_stock(inventaire, "Y", False)


# Objectif (calculer_reapprovisionnement): Cas nominal : retourne les quantités à commander pour les SKU en rupture ou critique
def test_calculer_reapprovisionnement_nominal():
    inventaire = {"A": 0, "B": 3, "C": 6, "D": 20}
    result = calculer_reapprovisionnement(inventaire, seuil_min=5, cible_stock=20)
    assert result == {"A": 20, "B": 17}
    # C (6) > seuil_min, D (20) > seuil_min => pas de commande


# Objectif (calculer_reapprovisionnement): Cas où aucun SKU n'est en dessous du seuil_min, résultat vide
def test_calculer_reapprovisionnement_empty_result():
    inventaire = {"X": 10, "Y": 15}
    result = calculer_reapprovisionnement(inventaire, seuil_min=5, cible_stock=20)
    assert result == {}


# Objectif (calculer_reapprovisionnement): Erreur : seuil_min négatif doit lever ValueError
def test_calculer_reapprovisionnement_invalid_seuil_min():
    inventaire = {"Z": 1}
    with pytest.raises(ValueError):
        calculer_reapprovisionnement(inventaire, seuil_min=-1, cible_stock=10)


# Objectif (calculer_reapprovisionnement): Erreur : cible_stock <= seuil_min doit lever ValueError
def test_calculer_reapprovisionnement_invalid_cible_stock():
    inventaire = {"Z": 1}
    with pytest.raises(ValueError):
        calculer_reapprovisionnement(inventaire, seuil_min=5, cible_stock=5)


# Objectif (calculer_reapprovisionnement): Erreur : stock négatif dans l'inventaire doit lever ValueError
def test_calculer_reapprovisionnement_negative_stock_in_inventory():
    inventaire = {"BAD": -3}
    with pytest.raises(ValueError):
        calculer_reapprovisionnement(inventaire, seuil_min=5, cible_stock=20)
