# Choix techniques et architecture (Côté IA & Pipeline)

## 1. Justifications rapides (Semaine 1)

1. **Outils de test et mesure (`pytest` + `pytest-cov` + `mutmut`)** : `pytest` est le standard Python pour des tests concis et paramétrables ; `pytest-cov` mesure la couverture lignes/branches ; `mutmut` automatise l'injection de fautes (mutation testing) pour évaluer la qualité réelle des assertions.
2. **Modèle LLM et client unifié (`scripts/llm_client.py`)** : Client léger sans dépendance lourde (stdlib `urllib`), compatible Gemini, OpenAI/Groq et Ollama local via `.env`. Permet de changer de modèle ou de basculer sur un modèle local en cas de quota limité.
3. **Agent unique séquentiel (Génération puis Renforcement)** : Un seul flux contrôlé par scripts (`generate.py` -> `validate.py` -> `measure.py` -> `reinforce.py`) évite la sur-ingénierie multi-agents et garantit la reproductibilité scientifique des mesures avant/après.
4. **Validation stricte par contrat JSON (`pydantic`)** : Chaque réponse du LLM est validée par `scripts/schemas.py` (syntaxe Python vérifiée via `ast.parse`, nommage `test_*`, champs obligatoires), avec **2 essais maximum** en cas de JSON invalide.
5. **Cache brut et démo de secours (`prompts/raw/` + `--replay`)** : Chaque appel archive prompt, réponse brute, tokens et durée, permettant le chiffrage des coûts et une démonstration hors-ligne déterministe.

## 2. Contrat de fichiers entre Membre A (IA) et Membre B (Mesure)

| Artefact | Producteur | Consommateur | Rôle |
|---|---|---|---|
| `tests_generated/v0/test_*.py` | Membre A (`generate.py`) | Membre B (`validate.py`, `measure.py`) | Suite de tests initiale |
| `results/survivants.json` | Membre B (`extract_survivors.py`) | Membre A (`reinforce.py`) | Liste des mutants survivants (`module`, `mutant_id`, `diff`) |
| `tests_generated/iter1/test_*.py` | Membre A (`reinforce.py`) | Membre B (`validate.py`, `measure.py`) | Suite renforcée après itération 1 |
| `prompts/raw/*.json` | Membre A (`llm_client.py`) | Membre A + B (coûts & démo) | Réponses brutes, tokens, latence |
| `journal_prompts.md` | Membre A | Membre B (relecture) + Rapport | Traçabilité des prompts et décisions |
