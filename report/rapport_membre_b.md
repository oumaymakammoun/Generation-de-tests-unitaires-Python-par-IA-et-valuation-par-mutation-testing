# Sections du rapport — Membre B (Côté mesure et analyse)

> Ce document contient les sections rédigées par **Membre B** (sections 2, 6, 7, moitié de 8, et 9), prêtes à être intégrées dans `report/rapport.pdf` avec les sections de Membre A.

---

## 2. Contexte : tests unitaires, couverture et mutation testing

Les **tests unitaires** vérifient de manière isolée le comportement attendu d'une fonction ou d'un module à partir de spécifications (docstrings, annotations de type, cas nominaux et cas d'erreur). Pour évaluer la qualité d'une suite de tests, la métrique la plus répandue est la **couverture de code** (couverture de lignes et couverture de branches via `pytest-cov`).

Toutefois, la couverture mesure uniquement si le code a été *exécuté*, pas s'il a été *vérifié* : un test sans assertion ou avec des assertions trop permissives peut atteindre **100 % de couverture** tout en laissant passer des bugs.

Le **mutation testing** pallie cette limite en injectant automatiquement de petites fautes syntaxiques (*mutants*) dans le code source (ex. remplacer `<` par `<=`, `or` par `and`, ou modifier une constante numérique). Un mutant est dit :
- **tué** (*killed*) si au moins un test échoue sur le code muté ;
- **survivant** (*survived*) si tous les tests continuent de passer malgré la faute injectée.

Le **mutation score** ($\text{mutants tués} / \text{mutants totaux}$) mesure ainsi la capacité réelle de la suite de tests à détecter des défauts. Dans ce projet, l'exécution sous Windows natif s'appuie sur **`cosmic-ray`** (alternative compatible Windows pur Python à `mutmut`, qui requiert Linux/WSL).

---

## 6. Résultats avant / après (tableaux, graphiques, coûts)

### 6.1 Validation des suites générées (`scripts/validate.py`)

Exécutée 3 fois sur le code original pour détecter les tests instables, erreurs de syntaxe/import ou assertions fausses :

| Suite | Total tests | Valides | Assertions fausses | Erreurs import/syntaxe | Instables | Taux JSON valide (LLM) |
|---|---:|---:|---:|---:|---:|---:|
| `tests_smoke/` (S1) | 4 | 4 (100 %) | 0 | 0 | 0 | N/A |
| `tests_generated/v0/` (S2) | 60 | **60 (100 %)** | 0 | 0 | 0 | **100 % (24/24)** |
| `tests_generated/iter1/` (S3) | 97 | **97 (100 %)** | 0 | 0 | 0 | **100 % (24/24)** |

### 6.2 Comparaison Avant (`v0`) / Après (`iter1`)

| Module | Tests (`v0` → `iter1`) | Couv. lignes / branches | Mutation Score Avant (`v0`) | Mutation Score Après (`iter1`) | Gain |
|---|---:|---:|---:|---:|---:|
| `src/comptes.py` | 60 → 97 | 100 % / 100 % | 86,49 % (32/37) | **100,00 %** (37/37) | **+13,51 pts** |
| `src/module_1.py` | 60 → 97 | 100 % / 100 % | 95,65 % (66/69) | **100,00 %** (69/69) | **+4,35 pts** |
| `src/module_2.py` | 60 → 97 | 100 % / 100 % | 81,21 % (121/149) | **99,33 %** (148/149) | **+18,12 pts** |
| `src/notes.py` | 60 → 97 | 100 % / 100 % | 89,31 % (117/131) | **90,84 %** (119/131) | **+1,53 pts** |
| **TOTAL** | **60 → 97** | **100 % / 100 %** | **87,05 % (336/386)** | **96,63 % (373/386)** | **+9,58 pts** |

### 6.3 Visualisations

Les trois graphiques générés par `scripts/plot_results.py` dans `results/figures/` illustrent ces résultats :
1. `results/figures/avant_apres_par_module.png` : progression du mutation score sur chaque module (notamment `+18,12 pts` sur `module_2.py` et `100 %` atteint sur `comptes.py` et `module_1.py`).
2. `results/figures/score_par_iteration.png` : évolution du mutation score global (`87,05 %` → `96,63 %`) alors que la couverture reste constante à `100 %`.
3. `results/figures/couverture_vs_mutation.png` : mise en évidence de l'écart entre couverture à `100 %` et mutation score réel sur `v0`, réduit après renforcement.

### 6.4 Chiffrage des coûts (tokens et temps)

| Poste | Détail mesuré |
|---|---|
| **Appels LLM — Génération (`generate.py`)** | 19 appels réels (`groq / openai/gpt-oss-120b`) : **50 993 tokens** (16 834 prompt + 34 159 complétion), **231,89 s** (~3 min 52 s) |
| **Appels LLM — Renforcement (`reinforce.py`)** | 42 appels réels : **195 960 tokens** (157 515 prompt + 38 445 complétion), **3 884,78 s** (~64 min 45 s, pauses API incluses) |
| **Total LLM** | **61 appels**, **246 953 tokens** |
| **Mesure couverture (`pytest-cov`)** | `0,94 s` (`v0`) et `0,87 s` (`iter1`) |
| **Mutation testing (`cosmic-ray`, 386 mutants)** | `217,69 s` (~3 min 38 s) sur `v0` ; `189,82 s` (~3 min 10 s) sur `iter1` |
| **Correction humaine** | **0 min** de correction de syntaxe/assertions (100 % de tests valides sur `v0` et `iter1`) ; ~15 min de relecture |
| **Écriture manuelle estimée (1 module)** | ~20 à 25 min pour écrire ~15 tests unitaires complets avec cas limites sur `src/module_2.py` |

---

## 7. Analyse des survivants

### 7.1 Taxonomie sur les 50 mutants survivants de `v0` (`results/classification_survivants.csv`)

| Catégorie | Nombre | Part (%) | Interprétation |
|---|---:|---:|---|
| **Cas limite oublié** (`cas_limite_oublie`) | 32 | 64,0 % | Bornes exactes (`== 0`, `== 1`, `== seuil_min`, valeurs entre `0` et `1`) absentes des tests initiaux |
| **Assertion trop faible** (`assertion_trop_faible`) | 11 | 22,0 % | Valeurs par défaut des paramètres (`seuil_min=5`, `cible_stock=20`, `solde_initial=0`) non vérifiées aux frontières |
| **Branche non testée** (`branche_non_testee`) | 4 | 8,0 % | Gardes défensives (`isinstance(..., bool)`, clé `'actif'` absente d'un dictionnaire) |
| **Mutant équivalent** (`equivalent`) | 3 | 6,0 % | Mutation sémantiquement indiscernable du code original |
| **Total** | **50** | **100,0 %** | |

Répartition par opérateur `cosmic-ray` : `NumberReplacer` (24 soit 48 %), `ReplaceComparisonOperator` (22 soit 44 %), `ReplaceOrWithAnd` (3 soit 6 %), `ReplaceFalseWithTrue` (1 soit 2 %).

### 7.2 Trois exemples commentés

1. **Cas « Couverture 100 % mais mutant survivant » (`cr_src.notes_d3692f08`, `src/notes.py:56`)**  
   - Mutation : `if m < 16.0:` → `if m != 16.0:` dans `determiner_mention`.  
   - Pourquoi il survit malgré 100 % de couverture : la suite `v0` testait `16.0` (qui donne `"Très bien"`) et des notes `< 16.0` (qui donnent `"Bien"`, etc.), couvrant ainsi les deux branches `True`/`False`. En revanche, aucune note strictement supérieure à `16.0` (ex. `18.0`) n'était testée ; avec `m != 16.0`, `18.0` renverrait à tort `"Bien"` au lieu de `"Très bien"`.

2. **Cas « Couverture 100 % mais mutant survivant » (`cr_src.module_2_a925687b`, `src/module_2.py:73`)**  
   - Mutation : `if qte <= seuil_min:` → `if qte < seuil_min:` dans `calculer_reapprovisionnement`.  
   - Pourquoi il survit : la branche `True` était couverte par une quantité strictement inférieure à `seuil_min`, mais le cas frontière exact `qte == seuil_min` manquait.

3. **Cas « Mutant équivalent » (`cr_src.module_2_2fc27e23`, `src/module_2.py:24`)**  
   - Mutation : `if quantite == 0:` → `if quantite <= 0:` dans `evaluer_statut_stock`.  
   - Pourquoi il est équivalent : deux lignes plus haut (ligne 19), `if ... or quantite < 0: raise ValueError(...)` rejette déjà toute quantité négative. À la ligne 24, `quantite == 0` et `quantite <= 0` sont donc strictement équivalents et aucun test ne peut tuer ce mutant.

---

## 8. Limites, esprit critique, éthique (Moitié Membre B)

- **L'illusion du 100 % de couverture** : nos mesures montrent qu'une suite atteignant **100 % de couverture lignes et branches** sur `v0` laissait encore **50 mutants survivants** (dont 28 dans `module_2.py`, soit 81,21 % de mutation score).
- **Mutants équivalents (6 %)** : aucun test ne peut tuer un mutant équivalent, ce qui impose une borne supérieure réaliste au mutation score atteignable (< 100 % sur certains modules comme `notes.py` ou `module_2.py`).
- **Coût d'exécution du mutation testing** : `cosmic-ray` nécessite environ **3 min 10 s à 3 min 38 s** pour 386 mutants sur ~300 lignes de code, contre `< 1 s` pour `pytest-cov`. Sur de gros projets, un ciblage incrémental ou par module critique est indispensable.
- **Risque de validation circulaire** : un test généré par LLM peut recopier un bug du code source ; la relecture humaine de la spécification (docstrings) reste nécessaire avant d'accepter une suite.

---

## 9. Conclusion

Ce projet démontre l'apport concret du **couplage IA + mutation testing** sur 4 modules Python :
- La génération initiale guidée (`G-v2`) produit **60/60 tests valides** atteignant déjà **100 % de couverture**, mais un mutation score de **87,05 %** (50 survivants).
- Une seule itération de renforcement ciblé (`R-v1` sur `survivants.json`) ajoute **37 tests valides** et fait passer le mutation score global à **96,63 %** (**+9,58 points**, dont **100 %** sur `comptes.py` et `module_1.py`), pour un coût total maîtrisé et sans aucune erreur de syntaxe ni test instable.
