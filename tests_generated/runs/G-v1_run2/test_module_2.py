"""Tests générés automatiquement pour src/module_2.py (G-v1, run 2)."""

import pytest
from src.module_2 import evaluer_statut_stock, ajouter_stock, prelever_stock, calculer_reapprovisionnement


# Objectif (evaluer_statut_stock): quantite 0 doit retourner 'RUPTURE'
def test_evaluer_stock_rupture_zero():
    assert evaluer_statut_stock(0) == 'RUPTURE'


# Objectif (evaluer_statut_stock): quantite <= seuil_min doit retourner 'CRITIQUE'
def test_evaluer_stock_critique():
    assert evaluer_statut_stock(3) == 'CRITIQUE'


# Objectif (evaluer_statut_stock): quantite entre seuil_min et seuil_max doit retourner 'NORMAL'
def test_evaluer_stock_normal():
    assert evaluer_statut_stock(50) == 'NORMAL'


# Objectif (evaluer_statut_stock): quantite > seuil_max doit retourner 'SURSTOCK'
def test_evaluer_stock_surstock():
    assert evaluer_statut_stock(150) == 'SURSTOCK'


# Objectif (evaluer_statut_stock): bool comme quantite doit lever ValueError
def test_evaluer_stock_invalid_quantity_bool():
    with pytest.raises(ValueError):
        evaluer_statut_stock(True)


# Objectif (evaluer_statut_stock): seuil_min négatif doit lever ValueError
def test_evaluer_stock_invalid_seuils():
    with pytest.raises(ValueError):
        evaluer_statut_stock(10, seuil_min=-1, seuil_max=20)


# Objectif (ajouter_stock): SKU est normalisé (strip+upper) et la quantité est ajoutée
def test_ajouter_stock_normalization():
    inventaire={}
    result=ajouter_stock(inventaire,"  abc123 ",5)
    assert result==5
    assert inventaire=={"ABC123":5}


# Objectif (ajouter_stock): SKU vide après strip doit lever ValueError
def test_ajouter_stock_invalid_sku_empty():
    with pytest.raises(ValueError):
        ajouter_stock({},"   ",1)


# Objectif (ajouter_stock): quantite <=0 ou bool doit lever ValueError
def test_ajouter_stock_invalid_quantity():
    with pytest.raises(ValueError):
        ajouter_stock({},"SKU",0)
    with pytest.raises(ValueError):
        ajouter_stock({},"SKU",False)


# Objectif (prelever_stock): prélever diminue le stock et retourne la nouvelle quantité
def test_prelever_stock_success():
    inventaire={"ITEM":10}
    new_qty=prelever_stock(inventaire,"item",4)
    assert new_qty==6
    assert inventaire["ITEM"]==6


# Objectif (prelever_stock): SKU absent doit lever KeyError
def test_prelever_stock_missing_sku():
    with pytest.raises(KeyError):
        prelever_stock({"A":5},"B",1)


# Objectif (prelever_stock): quantite supérieure au stock doit lever ValueError
def test_prelever_stock_insufficient():
    inventaire={"X":3}
    with pytest.raises(ValueError):
        prelever_stock(inventaire,"X",5)


# Objectif (calculer_reapprovisionnement): retourne les commandes pour les SKU sous le seuil_min
def test_calculer_reapprovisionnement_basic():
    inventaire={"A":2,"B":6,"C":0}
    result=calculer_reapprovisionnement(inventaire,seuil_min=5,cible_stock=20)
    assert result=={"A":18,"C":20}


# Objectif (calculer_reapprovisionnement): seuil_min négatif ou cible_stock <= seuil_min doit lever ValueError
def test_calculer_reapprovisionnement_invalid_params():
    with pytest.raises(ValueError):
        calculer_reapprovisionnement({"A":1},seuil_min=-1,cible_stock=10)
    with pytest.raises(ValueError):
        calculer_reapprovisionnement({"A":1},seuil_min=5,cible_stock=5)


# Objectif (calculer_reapprovisionnement): stock négatif dans l'inventaire doit lever ValueError
def test_calculer_reapprovisionnement_negative_stock():
    with pytest.raises(ValueError):
        calculer_reapprovisionnement({"BAD":-3},seuil_min=5,cible_stock=15)
