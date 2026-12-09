PYTHON ?= python3
TESTS_DIR ?= tests_generated/v0
ITERATION ?= avant
OUT_CSV ?= results/$(ITERATION).csv

.PHONY: help install smoke generate validate measure extract-survivors reinforce plots clean

help:
	@echo "Cibles disponibles :"
	@echo "  make install           Installe les dépendances dans .venv"
	@echo "  make smoke             Exécute validate + measure sur tests_smoke/"
	@echo "  make generate          Génère les tests initiaux (Membre A)"
	@echo "  make validate          Valide les tests (3 exécutions) dans $(TESTS_DIR)"
	@echo "  make measure           Mesure couverture + mutmut -> $(OUT_CSV)"
	@echo "  make extract-survivors Extrait les mutants survivants -> results/survivants.json"
	@echo "  make reinforce         Renforce les tests à partir de survivants.json (Membre A)"
	@echo "  make plots             Génère les 3 graphiques dans results/figures/"
	@echo "  make clean             Supprime les caches de couverture et mutmut"

install:
	$(PYTHON) -m venv .venv
	.venv/bin/pip install --upgrade pip
	.venv/bin/pip install -r requirements.txt

smoke:
	$(PYTHON) -m scripts.validate --tests-dir tests_smoke --runs 3 --out results/validation_smoke.csv
	$(PYTHON) -m scripts.measure --tests-dir tests_smoke --iteration smoke --out results/smoke.csv

generate:
	$(PYTHON) -m scripts.generate --prompt G-v2

validate:
	$(PYTHON) -m scripts.validate --tests-dir $(TESTS_DIR) --runs 3 --out results/validation_report.csv

measure:
	$(PYTHON) -m scripts.measure --tests-dir $(TESTS_DIR) --iteration $(ITERATION) --out $(OUT_CSV)

extract-survivors:
	$(PYTHON) -m scripts.extract_survivors --out results/survivants.json --classification-csv results/classification_survivants.csv --limit 50

reinforce:
	$(PYTHON) -m scripts.reinforce --survivors results/survivants.json --tests-dir tests_generated/v0 --out-dir tests_generated/iter1

plots:
	$(PYTHON) -m scripts.plot_results --avant results/avant.csv --iter1 results/iter1.csv --out-dir results/figures

clean:
	rm -rf .pytest_cache .coverage coverage.xml htmlcov .mutmut-cache mutants __pycache__
