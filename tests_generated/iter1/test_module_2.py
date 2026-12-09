"""Tests générés automatiquement pour src/module_2.py (G-v2, run 2)."""

import pytest
from src.module_2 import evaluer_statut_stock, ajouter_stock, prelever_stock, calculer_reapprovisionnement
from src.module_2 import evaluer_statut_stock
from src.module_2 import calculer_reapprovisionnement
from src.module_2 import ajouter_stock
from src.module_2 import prelever_stock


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

# Renforcement mutant cr_src.module_2_276f15c1 (evaluer_statut_stock): Vérifier que seuil_min=0 est accepté et que la fonction retourne le statut correct, ce qui fait échouer le mutant qui lève une ValueError pour ce même cas.
def test_evaluer_statut_stock_seuil_min_zero_allowed():
    # seuil_min à 0 doit être accepté dans l'implémentation originale
    result = evaluer_statut_stock(0, seuil_min=0, seuil_max=10)
    assert result == "RUPTURE"

# Renforcement mutant cr_src.module_2_e9b04e1b (calculer_reapprovisionnement): Verify that calculer_reapprovisionnement accepts seuil_min=0 and returns correct reorder quantities, which makes the mutant (that raises ValueError for seuil_min<=0) fail.
def test_calculer_reapprovisionnement_seuil_min_zero_allowed():
    inventaire = {"A": 0, "B": 5}
    result = calculer_reapprovisionnement(inventaire, seuil_min=0, cible_stock=10)
    assert result == {"A": 10}

# Renforcement mutant cr_src.module_2_18706c5b (evaluer_statut_stock): Vérifier que la fonction lève ValueError lorsque seuil_max est inférieur à seuil_min; le mutant ne lève pas d'exception et le test échoue.
def test_evaluer_statut_stock_invalid_seuil_max_less_than_min():
    # seuil_max < seuil_min doit déclencher une ValueError dans l'implémentation originale
    with pytest.raises(ValueError):
        evaluer_statut_stock(10, seuil_min=10, seuil_max=5)

# Renforcement mutant cr_src.module_2_9f3690eb (evaluer_statut_stock): Vérifier que toute quantité strictement comprise entre 0 et seuil_min est classée comme 'CRITIQUE', ce qui fait échouer le mutant qui classerait ces valeurs comme 'NORMAL'.
def test_evaluer_statut_stock_critique_below_seuil_min():
    # Quantité positive inférieure à seuil_min doit être 'CRITIQUE'
    assert evaluer_statut_stock(1, seuil_min=5, seuil_max=100) == "CRITIQUE"

# Renforcement mutant cr_src.module_2_c248bdee (ajouter_stock): Vérifie que ajouter_stock lève ValueError pour une quantité négative, ce qui échoue dans le mutant qui accepte la valeur négative.
def test_ajouter_stock_invalid_quantity_negative():
    inventaire = {}
    with pytest.raises(ValueError):
        ajouter_stock(inventaire, "SKU", -5)

# Renforcement mutant cr_src.module_2_d78738e6 (calculer_reapprovisionnement): Verify that calculer_reapprovisionnement raises ValueError when cible_stock is less than seuil_min, which the original implementation does but the mutant fails to raise, thus killing the mutant.
def test_calculer_reapprovisionnement_cible_stock_less_than_seuil_min_raises():
    inventaire = {"A": 0}
    with pytest.raises(ValueError):
        calculer_reapprovisionnement(inventaire, seuil_min=10, cible_stock=5)

# Renforcement mutant cr_src.module_2_d9c9c891 (prelever_stock): Vérifier que la fonction prelever_stock lève ValueError pour une quantité égale à 0, ce qui échoue dans le mutant qui accepte 0.
def test_prelever_stock_invalid_quantity_zero():
    inventaire = {"ITEM": 10}
    with pytest.raises(ValueError):
        prelever_stock(inventaire, "ITEM", 0)

# Renforcement mutant cr_src.module_2_a925687b (calculer_reapprovisionnement): Vérifie qu'un SKU dont la quantité est exactement égale à seuil_min génère une commande, ce qui échoue avec le mutant qui utilise < au lieu de <=.
def test_calculer_reapprovisionnement_includes_seuil_min():
    inventaire = {"E": 5}
    result = calculer_reapprovisionnement(inventaire, seuil_min=5, cible_stock=20)
    assert result == {"E": 15}

# Renforcement mutant cr_src.module_2_377d30b6 (evaluer_statut_stock): Vérifier que la fonction lève ValueError lorsque seuil_max < seuil_min ; le mutant ne lève pas d'exception, ce qui fait échouer le test.
def test_evaluer_statut_stock_invalid_seuil_max_less_than_min_mutant():
    with pytest.raises(ValueError):
        evaluer_statut_stock(10, seuil_min=5, seuil_max=3)

# Renforcement mutant cr_src.module_2_e1a0f815 (evaluer_statut_stock): Vérifier qu'une quantité strictement positive inférieure à seuil_min retourne "CRITIQUE". Le code original passe, le mutant renvoie "NORMAL", ce qui fait échouer le test et tue le mutant.
def test_evaluer_statut_stock_critique_below_seuil_min_nonzero():
    # Quantité positive strictement inférieure à seuil_min doit être classée comme CRITIQUE
    assert evaluer_statut_stock(2, seuil_min=5, seuil_max=100) == "CRITIQUE"

# Renforcement mutant cr_src.module_2_6838f3ec (calculer_reapprovisionnement): Vérifier que calculer_reapprovisionnement lève ValueError lorsque cible_stock est strictement inférieur à seuil_min, ce qui fait échouer le mutant qui ne lève pas d'exception dans ce cas.
def test_calculer_reapprovisionnement_cible_stock_strictly_less_raises():
    inventaire = {"PROD": 0}
    with pytest.raises(ValueError):
        calculer_reapprovisionnement(inventaire, seuil_min=10, cible_stock=5)

# Renforcement mutant cr_src.module_2_d25b9c3b (prelever_stock): Vérifier que le prélèvement d'une quantité exactement égale au stock disponible réussit (retourne 0 et met à jour l'inventaire). Le mutant lèvera une ValueError, ce qui fait échouer le test et tue le mutant.
def test_prelever_stock_exact_quantity_success():
    inventaire = {"ITEM": 7}
    # La quantité demandée est exactement le stock disponible
    result = prelever_stock(inventaire, " item ", 7)
    assert result == 0
    assert inventaire["ITEM"] == 0

# Renforcement mutant cr_src.module_2_f0a77255 (prelever_stock): Vérifier que prelever_stock lève ValueError lorsqu'une quantité booléenne True est fournie. L'implémentation originale lève l'exception, le mutant ne le fait pas, ce qui fait échouer le test sur le mutant.
def test_prelever_stock_invalid_quantity_bool_true():
    inventaire = {"SKU": 5}
    with pytest.raises(ValueError):
        prelever_stock(inventaire, "SKU", True)

# Renforcement mutant cr_src.module_2_6ec61dfd (evaluer_statut_stock): Vérifier que, avec les paramètres par défaut, une quantité égale à 6 est classée comme 'NORMAL'. Le mutant, qui fixe seuil_min à 6, classerait 6 comme 'CRITIQUE', ce qui fait échouer le test sur le mutant.
def test_evaluer_statut_stock_default_seuil_min_boundary():
    # Avec les valeurs par défaut (seuil_min=5, seuil_max=100),
    # la quantité 6 doit être considérée comme 'NORMAL'.
    assert evaluer_statut_stock(6) == "NORMAL"

# Renforcement mutant cr_src.module_2_f707ee6f (evaluer_statut_stock): Vérifie que, avec les paramètres par défaut, une quantité égale à l'ancien seuil_min (5) retourne "CRITIQUE". Le mutant renvoie "NORMAL", ce qui fait échouer le test.
def test_evaluer_statut_stock_default_seuil_min_critical():
    assert evaluer_statut_stock(5) == "CRITIQUE"

# Renforcement mutant cr_src.module_2_8bc66687 (evaluer_statut_stock): Vérifier qu'avec le seuil_max par défaut (100), une quantité supérieure à 100 est classée comme 'SURSTOCK'. Le mutant, qui fixe seuil_max à 101, retournerait 'NORMAL', faisant échouer ce test.
def test_evaluer_statut_stock_surstock_default_seuil_max():
    # Quantité au‑delà du seuil_max par défaut (100) doit être 'SURSTOCK'
    assert evaluer_statut_stock(101) == "SURSTOCK"

# Renforcement mutant cr_src.module_2_d9bd54dc (evaluer_statut_stock): Vérifier que, avec les paramètres par défaut (seuil_max=100), une quantité égale à 100 est classée comme 'NORMAL'. Le mutant, qui fixe seuil_max à 99, classerait 100 comme 'SURSTOCK', faisant échouer le test.
def test_evaluer_statut_stock_default_seuil_max_boundary():
    assert evaluer_statut_stock(100) == "NORMAL"

# Renforcement mutant cr_src.module_2_e6a8f347 (evaluer_statut_stock): Vérifier que la fonction accepte seuil_min=0 et retourne le bon statut pour une quantité positive, ce qui fait échouer le mutant qui lèverait ValueError.
def test_evaluer_statut_stock_seuil_min_zero_with_positive_quantity():
    # Avec seuil_min=0, une quantité positive (ex: 1) doit être classée comme 'NORMAL'
    result = evaluer_statut_stock(1, seuil_min=0, seuil_max=10)
    assert result == "NORMAL"

# Renforcement mutant cr_src.module_2_91b3ca68 (ajouter_stock): Vérifier que ajouter_stock accepte une quantité de 1. L'implémentation originale renvoie le nouveau stock, tandis que le mutant lève une ValueError, ce qui fait échouer le test sur le mutant.
def test_ajouter_stock_quantity_one_allowed():
    inventaire = {}
    result = ajouter_stock(inventaire, "sku", 1)
    assert result == 1
    assert inventaire == {"SKU": 1}

# Renforcement mutant cr_src.module_2_4e25b01b (prelever_stock): Vérifier que prelever_stock accepte une quantité de 1 (valide) ; le mutant la rejette, ce qui tue le mutant.
def test_prelever_stock_quantity_one_success():
    inventaire = {"ITEM": 5}
    # prélèvement de 1 unité doit réussir et retourner le nouveau stock (4)
    result = prelever_stock(inventaire, " item ", 1)
    assert result == 4
    assert inventaire["ITEM"] == 4

# Renforcement mutant cr_src.module_2_3fb3fbbc (prelever_stock): Vérifier que prelever_stock lève ValueError pour une quantité égale à 0, ce qui tue le mutant qui accepte 0.
def test_prelever_stock_zero_quantity_raises():
    inventaire = {"ITEM": 5}
    with pytest.raises(ValueError):
        prelever_stock(inventaire, "ITEM", 0)

# Renforcement mutant cr_src.module_2_3089fe1d (calculer_reapprovisionnement): Ensure that with the default seuil_min=5 a quantity of 6 does not generate a reorder; the mutant uses seuil_min=6 and would generate a reorder, causing the test to fail.
def test_calculer_reapprovisionnement_default_seuil_min_boundary():
    inventaire = {"B": 6, "C": 10}
    result = calculer_reapprovisionnement(inventaire)  # uses default seuil_min=5, cible_stock=20
    assert result == {}  # original returns empty, mutant would return {"B": 14}

# Renforcement mutant cr_src.module_2_a97a4023 (calculer_reapprovisionnement): Vérifie que l'appel avec les paramètres par défaut génère une commande pour un SKU dont la quantité est exactement égale à l'ancien seuil_min (5). Le mutant, ayant seuil_min=4 par défaut, ne génère pas de commande, ce qui fait échouer le test sur le mutant.
def test_calculer_reapprovisionnement_default_seuil_min_boundary_inclusive():
    inventaire = {"E": 5}
    result = calculer_reapprovisionnement(inventaire)  # utilise les valeurs par défaut seuil_min=5, cible_stock=20
    assert result == {"E": 15}

# Renforcement mutant cr_src.module_2_2fdd0626 (calculer_reapprovisionnement): Vérifie que la fonction utilise la valeur par défaut cible_stock=20 lorsqu'aucun argument n'est fourni, ce qui tue le mutant qui a changé cette valeur à 21.
def test_calculer_reapprovisionnement_default_cible_stock():
    inventaire = {"X": 0}
    result = calculer_reapprovisionnement(inventaire)  # utilise les valeurs par défaut seuil_min=5, cible_stock=20
    assert result == {"X": 20}

# Renforcement mutant cr_src.module_2_e3813312 (calculer_reapprovisionnement): Vérifier que la fonction utilise la valeur par défaut cible_stock=20; le mutant utilise 19, ce qui fait échouer le test.
def test_calculer_reapprovisionnement_default_cible_stock_quantity_one():
    inventaire = {"A": 1}
    # seuil_min par défaut = 5, cible_stock par défaut = 20 dans l'implémentation originale
    result = calculer_reapprovisionnement(inventaire)
    assert result == {"A": 19}

# Renforcement mutant cr_src.module_2_b4c697a1 (calculer_reapprovisionnement): Verify that calculer_reapprovisionnement accepts seuil_min=0 and returns an empty dict for an empty inventory, causing the mutant (which raises ValueError for seuil_min<1) to fail.
def test_calculer_reapprovisionnement_seuil_min_zero_empty_inventory():
    # With seuil_min=0 the function should not raise and should return an empty dict when inventory is empty.
    result = calculer_reapprovisionnement({}, seuil_min=0, cible_stock=20)
    assert result == {}

# Renforcement mutant cr_src.module_2_06993446 (calculer_reapprovisionnement): Verify that a stock quantity of -1 triggers a ValueError; the original raises, the mutant does not, thus killing the mutant.
def test_calculer_reapprovisionnement_negative_one_raises():
    inventaire = {"BAD": -1}
    with pytest.raises(ValueError):
        calculer_reapprovisionnement(inventaire, seuil_min=5, cible_stock=20)
