# Génération de tests unitaires Python par IA et évaluation par mutation testing

Projet en binôme (**Membre A** : côté IA / prompts / génération / renforcement ; **Membre B** : côté environnement / validation / couverture / mutation testing / analyse des survivants / graphiques).

## Structure du dépôt

- `src/` : système sous test (4 modules Python de 60 à 100 lignes avec docstrings et annotations de type : `module_1.py`, `comptes.py`, `module_2.py`, `notes.py`).
- `tests_smoke/` : tests de fumée (1 test par module) pour valider la chaîne de mesure dès la Semaine 1.
- `tests_generated/` : suites générées par l'IA (`v0/`, `iter1/`, `iter2/`).
- `prompts/` : templates de prompts (`G-v1.txt`, `G-v2.txt`, `R-v1.txt`), schéma JSON et réponses brutes (`prompts/raw/`).
- `scripts/` :
  - Membre A : `generate.py`, `reinforce.py`, `llm_client.py`, `schemas.py`
  - Membre B : `validate.py`, `measure.py`, `extract_survivors.py`, `plot_results.py`
- `results/` : `avant.csv`, `iter1.csv`, `iter2.csv`, `survivants.json`, `classification_survivants.csv`, `figures/`.
- `report/` : rapport final et diapositives.

## Installation de l'environnement (100 % Windows natif)

Sous Windows (PowerShell) :

```powershell
python -m venv .venv-win
.\.venv-win\Scripts\pip install -r requirements.txt
```

- Sous **Windows**, `measure.py` et `extract_survivors.py` utilisent automatiquement **`cosmic-ray`** (compatible Windows pur Python).
- Sous **Linux / WSL**, ils utilisent automatiquement **`mutmut`**.

## Commandes principales (PowerShell)

```powershell
# Semaine 1 : test de la chaîne de mesure sur les tests de fumée
.\.venv-win\Scripts\python -m scripts.validate --tests-dir tests_smoke --runs 3 --out results/validation_smoke.csv
.\.venv-win\Scripts\python -m scripts.measure --tests-dir tests_smoke --iteration smoke --out results/smoke.csv

# Semaine 2 : génération, validation (3 runs) et mesure AVANT
.\.venv-win\Scripts\python -m scripts.generate --prompt G-v2
.\.venv-win\Scripts\python -m scripts.validate --tests-dir tests_generated/v0 --runs 3 --out results/validation_report.csv
.\.venv-win\Scripts\python -m scripts.measure --tests-dir tests_generated/v0 --iteration avant --out results/avant.csv

# Semaine 3 : extraction des survivants, renforcement IA et mesure itération 1
.\.venv-win\Scripts\python -m scripts.extract_survivors --out results/survivants.json --classification-csv results/classification_survivants.csv --limit 50
.\.venv-win\Scripts\python -m scripts.reinforce --survivors results/survivants.json --tests-dir tests_generated/v0 --out-dir tests_generated/iter1
.\.venv-win\Scripts\python -m scripts.validate --tests-dir tests_generated/iter1 --runs 3 --out results/validation_iter1.csv
.\.venv-win\Scripts\python -m scripts.measure --tests-dir tests_generated/iter1 --iteration iter1 --out results/iter1.csv

# Semaine 4 : graphiques et synthèse des coûts
.\.venv-win\Scripts\python -m scripts.plot_results --avant results/avant.csv --iter1 results/iter1.csv --out-dir results/figures
```

## Contrat de fichiers A ↔ B

| Fichier | Producteur | Consommateur | Contenu |
|---|---|---|---|
| `tests_generated/v0/` | Membre A | Membre B | Suite initiale générée et corrigée |
| `results/survivants.json` | Membre B | Membre A | Mutants survivants (`module`, `mutant_id`, `function`, `line`, `diff`) |
| `results/avant.csv`, `iter1.csv` | Membre B | A + B (rapport) | Couverture lignes/branches, mutation score, durée |
| `journal_prompts.md` | Membre A | Membre B (relecture) | Historique des prompts et décisions |
