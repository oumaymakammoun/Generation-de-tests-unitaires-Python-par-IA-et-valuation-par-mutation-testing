# Plan des diapositives — Membre B (Résultats, Survivants, Limites chiffrées)

## Slide 1 : Métriques & Environnement de mesure
- Outils : `pytest` + `pytest-cov` (lignes & branches) + `cosmic-ray` (Windows natif, 386 mutants sur 4 modules).
- Validation systématique sur 3 exécutions (`scripts/validate.py`) : **100 % de tests valides** (`60/60` en `v0`, `97/97` en `iter1`), **0 test instable**.

## Slide 2 : Résultats Avant (`v0`) vs Après (`iter1`)
- Tableau synthétique :
  - `comptes.py` : 86,49 % → **100,00 %** (+13,51 pts)
  - `module_1.py` : 95,65 % → **100,00 %** (+4,35 pts)
  - `module_2.py` : 81,21 % → **99,33 %** (+18,12 pts)
  - `notes.py` : 89,31 % → **90,84 %** (+1,53 pts)
  - **Global : 87,05 % → 96,63 % (+9,58 pts, +37 mutants tués)**
- Insérer `results/figures/avant_apres_par_module.png`.

## Slide 3 : Couverture 100 % ≠ Qualité des assertions
- Sur `v0`, **100 % de couverture lignes et branches** mais **50 mutants survivants**.
- Insérer `results/figures/couverture_vs_mutation.png` et `results/figures/score_par_iteration.png`.

## Slide 4 : Analyse des 50 survivants (`v0`)
- Taxonomie : **64 %** cas limites oubliés (32), **22 %** assertions/valeurs par défaut faibles (11), **8 %** branches non testées (4), **6 %** mutants équivalents (3).
- Exemple clé : `if m < 16.0:` → `if m != 16.0:` (`src/notes.py:56`) — 100 % couvert mais note `> 16.0` absente.

## Slide 5 : Coûts chiffrés, limites & conclusion
- **Coûts** : 246 953 tokens LLM (61 appels), ~3 min 30 s par campagne `cosmic-ray` (vs `< 1 s` pour `pytest-cov`).
- **Limites** : mutants équivalents (6 %), coût temps du mutation testing sur gros dépôts, nécessité de relire les assertions par rapport aux docstrings.
- **Conclusion** : le renforcement guidé par les survivants comble efficacement l'angle mort de la couverture de code (+9,58 pts en 1 itération).
