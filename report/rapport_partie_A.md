# Rapport — Partie Membre A (Côté IA)

> Ce document rassemble la trame complète des sections dont **Membre A** est responsable dans le plan (Sections 1, 3, 4, 5 et moitié de 8). Complétez uniquement les valeurs chiffrées finales issues de `results/*.csv` et `prompts/raw/generation_stats.csv`.

---

## 1. Introduction

L'écriture manuelle de tests unitaires rigoureux est coûteuse et tend à privilégier les cas nominaux au détriment des cas limites. Les grands modèles de langage (LLM) permettent de générer rapidement des suites `pytest`, mais une couverture de code élevée ne garantit pas la détection de défauts : des tests peuvent exécuter toutes les lignes sans vérifier suffisamment les valeurs de retour ou les frontières conditionnelles.

Ce projet évalue l'apport d'une boucle **génération par IA -> mutation testing (`mutmut`) -> renforcement ciblé par l'IA** sur des modules Python. L'objectif est de mesurer si le renforcement guidé par les mutants survivants améliore significativement le *mutation score* par rapport à une génération initiale en un seul passage.

---

## 3. Système sous test et choix techniques

### 3.1 Système sous test
- **Périmètre** : 3 à 4 modules Python autonomes de 50 à 120 lignes dans `src/` (dont `src/comptes.py`, gestion de comptes bancaires avec `Decimal` et validation stricte), munis d'annotations de type et de docstrings servant de spécification fonctionnelle.
- **Justification** : Des modules courts et purs permettent à `mutmut` de rester rapide tout en offrant une densité suffisante de branches conditionnelles et de cas d'erreur.

### 3.2 Choix des outils et architecture
- **Framework de test & couverture** : `pytest` et `pytest-cov` (couverture lignes et branches).
- **Mutation testing** : `mutmut` (exécuté sous Linux/WSL), qui injecte systématiquement des fautes syntaxiques (opérateurs relationnels, constantes, négations) et mesure le taux de mutants tués.
- **Modèle LLM** : `openai/gpt-oss-120b` via l'API Groq (rapide, faible latence, format JSON supporté), encapsulé dans `scripts/llm_client.py` (client léger compatible Gemini / OpenAI / Groq / Ollama local pour pallier tout risque de quota).
- **Agent unique séquentiel** : Plutôt qu'une architecture multi-agents complexe, un pipeline déterministe en deux temps (génération puis renforcement) garantit la reproductibilité des mesures avant/après.
- **Contrat de validation (`pydantic`)** : `scripts/schemas.py` impose un schéma JSON strict vérifiant le nommage `test_*` et la syntaxe Python via `ast.parse`, avec **2 essais maximum** en cas d'erreur de format.

---

## 4. Pipeline et automatisation

Le pipeline repose sur une séparation nette entre production des tests (Membre A) et mesure (Membre B) via un contrat de fichiers :

1. **Génération (`scripts/generate.py`)** : lit les modules de `src/`, applique le template de prompt (`G-v1` ou `G-v2`), valide la sortie JSON avec Pydantic, écrit `tests_generated/v0/test_<module>.py` et archive la réponse brute + tokens + latence dans `prompts/raw/`.
2. **Validation & Mesure AVANT (`validate.py`, `measure.py` — Membre B)** : exécute `pytest`, classe les erreurs éventuelles, mesure la couverture et lance `mutmut` (`results/avant.csv`), puis extrait les mutants survivants dans `results/survivants.json`.
3. **Renforcement (`scripts/reinforce.py`)** : lit `results/survivants.json`, injecte le `diff` de chaque mutant et les tests existants dans `prompts/R-v1.txt`, demande un test tueur (ou la classification `equivalent`), vérifie l'absence de doublon et le passage sur le code original via `pytest`, puis produit `tests_generated/iter1/`.
4. **Reproductibilité & Démo de secours** : chaque interaction étant archivée dans `prompts/raw/*.json`, l'option `--replay` permet de rejouer l'intégralité du pipeline sans appel API lors de la soutenance.

---

## 5. Prompt engineering et journal de prompts

Trois prompts ont été conçus et comparés :
- **`G-v1` (code seul)** : les docstrings sont retirées automatiquement par `strip_docstrings()` pour évaluer la génération sans spécification textuelle. Résultats sur les 4 modules : 42/42 valides au run 1 (mais 95 % de couverture seulement) et 49/51 (96,08 %) au run 2.
- **`G-v2` (code + docstrings + règles `pytest` + exemple)** : guide explicitement l'IA sur les frontières (`<` vs `<=`), les branches, `pytest.raises` et les assertions précises (`pytest.approx`, `Decimal`). Résultats sur les 4 modules : 66/68 (97,06 %) au run 1 et 59/60 (98,33 %) au run 2, ramenés à **60/60 (100 %) et 100 % de couverture lignes & branches** après ~1 min de correction humaine sur 1 assertion (`test_verifier_admission_nominal_admitted`).
- **`R-v1` (renforcement ciblé)** : fournit le `diff` du mutant survivant et la suite existante, tout en autorisant le statut `equivalent`. Sur 38 mutants traités (`37` nouveaux tests ajoutés + `1` mutant équivalent `cr_src.module_2_2fc27e23`), la suite `iter1` atteint **97/97 tests valides (100 %)** et fait passer le *mutation score* global de **87,05 % à 96,63 %** (13 survivants restants : 12 dans `notes.py`, 1 dans `module_2.py`).
- **Coût total mesuré** : 50 993 tokens (231,89 s) pour la phase de génération (`G-v1` + `G-v2`) et 198 547 tokens (3 884,78 s avec pauses API 429) pour la phase de renforcement.

*(Voir l'annexe `journal_prompts.md` pour le détail chronologique de chaque essai, tokens consommés et décisions.)*

---

## 8. Limites, esprit critique et éthique (Moitié Membre A)

- **Risque d'oracle tautologique** : sans spécification fiable (docstring), un LLM peut recopier un bug du code source dans l'assertion du test, rendant le test vert mais inutile pour la détection de défauts.
- **Coût et non-déterminisme** : les sorties varient d'un run à l'autre (d'où la nécessité de 2 runs par variante et d'une température basse `0.2`), et l'envoi de chaque mutant survivant augmente la consommation de tokens.
- **Confidentialité & reproductibilité** : aucune clé API n'est versionnée (`.env` exclu par `.gitignore`), et le cache brut `prompts/raw/` assure la traçabilité scientifique des expériences.
