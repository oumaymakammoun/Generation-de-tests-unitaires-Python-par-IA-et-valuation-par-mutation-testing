# Génération de tests unitaires Python par IA et évaluation par mutation testing

Projet en binôme (Sujet 1 — 4 semaines) :
- **Membre A (côté IA)** : conception des prompts, génération (`generate.py`), renforcement sur mutants survivants (`reinforce.py`), validation JSON Pydantic, journal de prompts.
- **Membre B (côté mesure)** : validation (`validate.py`), couverture (`pytest-cov`), mutation testing (`mutmut`), extraction des survivants (`survivants.json`), graphiques et coûts.

---

## 1. Installation (clone neuf)

```powershell
# Créer et activer l'environnement virtuel
python -m venv .venv
.venv\Scripts\Activate.ps1

# Installer les dépendances
pip install -r requirements.txt

# Configurer la clé LLM (ne jamais commiter .env)
Copy-Item .env.example .env
# Puis renseigner LLM_PROVIDER, LLM_API_KEY et LLM_MODEL dans .env
```

---

## 2. Structure du dépôt

```text
src/                 # Modules Python sous test (avec docstrings et annotations de type)
tests_smoke/         # Tests de fumée initiaux
tests_generated/     # Suites générées : v0/, iter1/, iter2/
prompts/             # Templates (G-v1.txt, G-v2.txt, R-v1.txt), schema.json et réponses brutes (raw/)
scripts/             # generate.py, reinforce.py, llm_client.py, schemas.py (+ validate.py, measure.py)
results/             # avant.csv, iter1.csv, iter2.csv, survivants.json
docs/                # Justifications techniques et architecture
report/              # Rapport final et diapositives
journal_prompts.md   # Journal complet des essais et décisions
```

---

## 3. Commandes principales

### Côté IA (Membre A)

- **Génération initiale** (variante `G-v1` code seul ou `G-v2` code + docstrings + règles `pytest`) :
  ```powershell
  python scripts/generate.py --prompt G-v2 --out-dir tests_generated/v0
  ```
- **Campagne comparative (2 variantes × 2 runs)** :
  ```powershell
  python scripts/generate.py --prompt G-v1 --run 1 --keep-runs
  python scripts/generate.py --prompt G-v1 --run 2 --keep-runs
  python scripts/generate.py --prompt G-v2 --run 1 --keep-runs
  python scripts/generate.py --prompt G-v2 --run 2 --keep-runs
  ```
- **Renforcement à partir des mutants survivants** :
  ```powershell
  python scripts/reinforce.py --survivors results/survivants.json --tests-dir tests_generated/v0 --out-dir tests_generated/iter1
  ```
- **Démo de secours hors-ligne (sans appel API)** :
  ```powershell
  python scripts/generate.py --prompt G-v2 --module src/comptes.py --replay prompts/raw/<fichier>.json
  ```

### Exécution des tests et couverture

```powershell
pytest tests_generated/v0 -v --cov=src --cov-branch --cov-report=term-missing
```
