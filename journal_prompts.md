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
| _À compléter_ | `G-v1` | 1-2 | `openai/gpt-oss-120b` | _3-4 modules finaux_ | _-_ | _-_ | _-_ | _Lancer `G-v1` sur tous les modules (2 runs)_ | _Comparer avec G-v2_ |
| _À compléter_ | `G-v2` | 2 | `openai/gpt-oss-120b` | _3-4 modules finaux_ | _-_ | _-_ | _-_ | _Lancer le run 2 de `G-v2`_ | _Retenir la meilleure variante_ |
| _À compléter_ | `R-v1` | 1 | `openai/gpt-oss-120b` | _survivants_ | _-_ | _-_ | _-_ | _Renforcement itération 1 sur `survivants.json`_ | _Mesurer gain de mutation score_ |

## Notes d'itération

- **Règle d'or (Semaine 2)** : Ne jamais modifier une assertion générée uniquement pour la faire passer ; vérifier d'abord la docstring du module (l'IA peut avoir recopié un bug présent dans le code).
- **Traçabilité** : Toutes les réponses brutes du LLM sont archivées dans `prompts/raw/` avec horodatage, tokens et latence pour permettre le calcul des coûts et la démo de secours (`--replay`).
