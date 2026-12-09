# src/module_1.py
def calculer_remise(prix: float, quantite: int) -> float:
    """Retourne le prix total après remise.

    Règles : 10 % de remise si quantite >= 10, 20 % si quantite >= 50.
    Lève ValueError si prix < 0 ou quantite <= 0.
    """
    if prix < 0 or quantite <= 0:
        raise ValueError("prix ou quantité invalide")
    total = prix * quantite
    if quantite >= 50:
        return total * 0.8
    if quantite >= 10:
        return total * 0.9
    return total
