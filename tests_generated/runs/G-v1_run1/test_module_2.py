"""Tests générés automatiquement pour src/module_2.py (G-v1, run 1)."""

import pytest
from src.module_2 import evaluer_statut_stock, ajouter_stock, prelever_stock, calculer_reapprovisionnement


# Objectif (evaluer_statut_stock): Vérifie que la fonction renvoie 'RUPTURE' pour une quantité nulle
def test_evaluer_statut_stock_rupture():
    assert evaluer_statut_stock(0) == 'RUPTURE'


# Objectif (evaluer_statut_stock): Vérifie le statut 'CRITIQUE' quand la quantité est <= seuil_min
def test_evaluer_statut_stock_critique():
    assert evaluer_statut_stock(3, seuil_min=5) == 'CRITIQUE'


# Objectif (evaluer_statut_stock): Vérifie le statut 'NORMAL' quand la quantité est entre seuil_min et seuil_max
def test_evaluer_statut_stock_normal():
    assert evaluer_statut_stock(50, seuil_min=5, seuil_max=100) == 'NORMAL'


# Objectif (evaluer_statut_stock): Vérifie le statut 'SURSTOCK' quand la quantité dépasse le seuil_max
def test_evaluer_statut_stock_surstock():
    assert evaluer_statut_stock(150, seuil_min=5, seuil_max=100) == 'SURSTOCK'


# Objectif (evaluer_statut_stock): Vérifie que ValueError est levée pour une quantité négative ou booléenne
def test_evaluer_statut_stock_invalid_quantity():
    with pytest.raises(ValueError):
        evaluer_statut_stock(-1)
    with pytest.raises(ValueError):
        evaluer_statut_stock(True)


# Objectif (ajouter_stock): Ajoute du stock et normalise le SKU
def test_ajouter_stock_normal():
    inventaire = {}
    result = ajouter_stock(inventaire, ' abc123 ', 10)
    assert result == 10
    assert inventaire == {'ABC123': 10}


# Objectif (ajouter_stock): Vérifie que ValueError est levée pour un SKU vide après strip
def test_ajouter_stock_empty_sku():
    inventaire = {}
    with pytest.raises(ValueError):
        ajouter_stock(inventaire, '   ', 5)


# Objectif (prelever_stock): Préleve du stock correctement
def test_prelever_stock_normal():
    inventaire = {'SKU1': 20}
    restant = prelever_stock(inventaire, 'sku1', 5)
    assert restant == 15
    assert inventaire['SKU1'] == 15


# Objectif (prelever_stock): Vérifie que KeyError est levée quand le SKU n'existe pas
def test_prelever_stock_missing_sku():
    inventaire = {'SKU1': 10}
    with pytest.raises(KeyError):
        prelever_stock(inventaire, 'unknown', 1)


# Objectif (prelever_stock): Vérifie que ValueError est levée quand la quantité demandée dépasse le stock disponible
def test_prelever_stock_insufficient():
    inventaire = {'SKU1': 3}
    with pytest.raises(ValueError):
        prelever_stock(inventaire, 'SKU1', 5)


# Objectif (calculer_reapprovisionnement): Calcule les quantités à commander pour les SKUs sous le seuil_min
def test_calculer_reapprovisionnement_basic():
    inventaire = {'A': 2, 'B': 6, 'C': 0}
    result = calculer_reapprovisionnement(inventaire, seuil_min=5, cible_stock=20)
    assert result == {'A': 18, 'C': 20}


# Objectif (calculer_reapprovisionnement): Vérifie que ValueError est levée pour seuil_min négatif ou cible_stock <= seuil_min
def test_calculer_reapprovisionnement_invalid_params():
    inventaire = {'A': 1}
    with pytest.raises(ValueError):
        calculer_reapprovisionnement(inventaire, seuil_min=-1, cible_stock=10)
    with pytest.raises(ValueError):
        calculer_reapprovisionnement(inventaire, seuil_min=5, cible_stock=5)


# Objectif (calculer_reapprovisionnement): Vérifie que ValueError est levée si un stock négatif est présent dans l'inventaire
def test_calculer_reapprovisionnement_negative_stock():
    inventaire = {'BAD': -3}
    with pytest.raises(ValueError):
        calculer_reapprovisionnement(inventaire, seuil_min=5, cible_stock=20)
