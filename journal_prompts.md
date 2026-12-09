# Journal des prompts (Membre A - côté IA)

Ce journal trace chaque essai de prompt (génération `G-v*` et renforcement `R-v*`), le modèle utilisé, les métriques obtenues (validité JSON, taux de tests valides, couverture/mutation) et la décision prise.

## Récapitulatif des variantes

| Version | Phase | Principe | Statut |
|---|---|---|---|
| `G-v1` | Génération | Code source seul (docstrings retirées) + contrat JSON minimal | Testé sur `module_1` |
| `G-v2` | Génération | Code + docstrings + annotations de type + règles `pytest` + exemple de bon test | À évaluer (Semaine 2) |
| `R-v1` | Renforcement | Code original + diff du mutant survivant + tests existants + option `equivalent` | Prêt pour Semaine 3 |

## Historique des essais

| Date | Version | Run | Modèle | Module(s) | JSON valide | Tests générés | Tests valides | Résultat / Observations | Décision |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-09 | `G-v2` | 0 (mock) | `mock-expert-v1` | `comptes`, `module_1` | 2/2 (100%) | 3 | 3/3 (100%) | Validation bout-en-bout du pipeline sans clé API | Pipeline validé, prêt pour runs réels |
| 2026-12-09 | `G-v1` | 1 | `groq / openai/gpt-oss-120b` | `module_1` | 1/1 (100%) | 5 | 5/5 (100%) | 1285 tokens, 4.17s. Couvre cas nominaux et erreurs, mais frontière `quantite == 10` non testée (`quantite=15`) | Livrable S1 atteint ; comparer avec `G-v2` en S2 |
| 2026-12-09 | `G-v2` | 1 | `groq / openai/gpt-oss-120b` | `comptes`, `module_1` | 2/2 (100%) | 24 (16 + 8) | 24/24 (100%) | 5092 tokens, 8.35s total. Couvre toutes les frontières (`10`, `50`, `9`, `49`) et les cas d'erreur | Très prometteur ; attendre les 3-4 modules finaux + run 2 |
| 2026-12-09 | `G-v1` | 1 (4 mod.) | `groq / openai/gpt-oss-120b` | `comptes`, `module_1`, `module_2`, `notes` | 4/4 (100%) | 42 | 42/42 (100%) | Couverture totale 95 % (lignes 57, 66 de `comptes` et 22, 39, 52 de `module_2` manquées) | Insuffisant sur les cas limites/exceptions |
| 2026-12-09 | `G-v1` | 2 (4 mod.) | `groq / openai/gpt-oss-120b` | `comptes`, `module_1`, `module_2`, `notes` | 4/4 (100%) | 51 | 49/51 (96.08%) | 2 `assertion_fausse`, 0 erreur syntaxe/import, 0 instable | Écarté au profit de `G-v2` |
| 2026-12-09 | `G-v2` | 1 (4 mod.) | `groq / openai/gpt-oss-120b` | `comptes`, `module_1`, `module_2`, `notes` | 4/4 (100%) | 68 | 66/68 (97.06%) | 2 `assertion_fausse`, 0 erreur syntaxe/import, 0 instable | Bonne richesse de tests |
| 2026-12-09 | `G-v2` | 2 (4 mod.) | `groq / openai/gpt-oss-120b` | `comptes`, `module_1`, `module_2`, `notes` | 4/4 (100%) | 60 | 59/60 (98.33%) -> **60/60 (100%)** | 1 `assertion_fausse` (`test_verifier_admission_nominal_admitted` : mention `"Passable"` au lieu de `"Assez bien"` pour 12.0). Corrigé en ~1 min après vérification docstring -> **100 % couverture lignes & branches** | **Variante `G-v2` retenue pour `v0`** |
| 2026-12-09 | `R-v1` | 1 (38/50 mut.) | `groq / openai/gpt-oss-120b` | `module_2` (28), `module_1` (3), `comptes` (5), `notes` (2) | 38/38 (100%) | +37 (total 97) | **97/97 (100%)** | 37 nouveaux tests valides + 1 mutant équivalent (`cr_src.module_2_2fc27e23`). Mutation score : **87.05 % → 96.63 %** (13 survivants restants : 12 dans `notes.py`, 1 dans `module_2.py`) | **Suite `iter1` validée (objectif atteint, itération 2 optionnelle)** |

## Bilan des coûts IA (mesurés dans `prompts/raw/`)

| Phase | Appels Groq | Tokens totaux | Temps total (avec pauses 429) |
|---|---|---|---|
| Génération (`G-v1` + `G-v2`, 2 runs) | 19 | 50 993 | 231.89 s (~3 min 52 s) |
| Renforcement (`R-v1`, 1re itération + essais) | 46 | 198 547 | 3 884.78 s (~64 min 45 s) |
| **Total IA** | **65** | **249 540** | **4 116.67 s** |

## Notes d'itération

- **Règle d'or (Semaine 2)** : Ne jamais modifier une assertion générée uniquement pour la faire passer ; vérifier d'abord la docstring du module (l'IA peut avoir recopié un bug présent dans le code).
- **Traçabilité** : Toutes les réponses brutes du LLM sont archivées dans `prompts/raw/` avec horodatage, tokens et latence pour permettre le calcul des coûts et la démo de secours (`--replay`).
