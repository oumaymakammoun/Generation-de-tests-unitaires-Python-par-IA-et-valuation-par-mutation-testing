# Plan des diapositives — Membre A (Côté IA)

Répartition soutenance :
- **Membre A** : Contexte, Pipeline, Prompts & Démo (`--replay` sans API).
- **Membre B** : Résultats chiffrés, Analyse des survivants & Limites chiffrées.

---

## Slide 1 — Titre & Problématique (Contexte)
- **Titre** : Génération de tests unitaires Python par IA et évaluation par mutation testing.
- **Constat** : Les LLM génèrent vite des tests `pytest`, mais une couverture à **100 %** ne garantit pas la qualité des assertions.
- **Question clé** : Le renforcement guidé par les mutants survivants (`mutmut`) améliore-t-il significativement le *mutation score* ?

## Slide 2 — Système sous test & Choix techniques
- **Système sous test** : 4 modules Python autonomes (`src/comptes.py`, `src/module_1.py`, `src/module_2.py`, `src/notes.py`), 127 statements, 78 branches.
- **Outils** : `pytest` + `pytest-cov` (couverture lignes/branches) + `mutmut` (386 mutants).
- **IA** : `openai/gpt-oss-120b` (Groq), client unifié `scripts/llm_client.py`, validation stricte **Pydantic** (`scripts/schemas.py`, 2 essais max), agent unique séquentiel.

## Slide 3 — Architecture du pipeline & Contrat de fichiers
- Schéma du flux : `src/*.py` → `generate.py` (`v0/`) → `validate.py` + `measure.py` (`avant.csv` + `survivants.json`) → `reinforce.py` (`iter1/`) → `measure.py` (`iter1.csv`).
- Séparation claire Membre A / Membre B via contrat de fichiers (`tests_generated/`, `survivants.json`, `results/*.csv`, `journal_prompts.md`).

## Slide 4 — Prompt Engineering : `G-v1` vs `G-v2` vs `R-v1`
- **`G-v1` (code seul)** : 42/42 (95 % couv.) au run 1 ; 49/51 (96,08 %) au run 2. Manque les bornes exactes.
- **`G-v2` (code + docstrings + règles `pytest` + exemple)** : 66/68 (97,06 %) au run 1 ; 59/60 → **60/60 (100 %)** au run 2 (~1 min de correction humaine sur 1 assertion vs docstring). **100 % de couverture lignes & branches**, mais **87,05 %** de *mutation score* (50 survivants).
- **`R-v1` (renforcement)** : diff du mutant + tests existants + option `equivalent`. Sur 38 mutants : `+37` tests valides + `1` équivalent identifié (`cr_src.module_2_2fc27e23`) → **97/97 tests valides (100 %)**, *mutation score* **87,05 % → 96,63 %**.

## Slide 5 — Démonstration en direct (Mode `--replay` hors-ligne)
- Commande 1 (Génération replay) :
  `python scripts/generate.py --prompt G-v2 --module src/comptes.py --replay prompts/raw/gen_G-v2_comptes_run2_try1_20261209T203116Z.json`
- Commande 2 (Renforcement replay) :
  `python scripts/reinforce.py --survivors results/survivants_exemple.json --limit 1 --replay prompts/raw/reinforce_comptes_src.comptes.x_creer_compte__mutmut_12_try1_20261209T162229Z.json`
- Commande 3 (Vérification `pytest`) :
  `pytest tests_generated/iter1 -q` → **97 passed**.
