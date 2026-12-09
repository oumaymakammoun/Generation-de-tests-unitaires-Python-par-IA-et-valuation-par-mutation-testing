"""Script de renforcement des tests à partir des mutants survivants (Membre A - côté IA).

Usage typique :
  python scripts/reinforce.py --survivors results/survivants.json --tests-dir tests_generated/v0 --out-dir tests_generated/iter1
  python scripts/reinforce.py --survivors results/survivants_exemple.json --provider mock
"""

from __future__ import annotations

import argparse
import ast
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Optional

from pydantic import ValidationError

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.llm_client import LLMClient, LLMResult, extract_json_text
from scripts.schemas import MutantRecord, ReinforcementResponse

MAX_ATTEMPTS = 2


def load_survivors(survivors_path: Path) -> list[MutantRecord]:
    """Charge results/survivants.json (accepte une liste JSON ou {'mutants': [...]})."""
    raw = survivors_path.read_text(encoding="utf-8").strip()
    if not raw:
        raise ValueError(f"Le fichier {survivors_path} est vide.")
    data = json.loads(raw)
    items = data["mutants"] if isinstance(data, dict) and "mutants" in data else data
    if not isinstance(items, list):
        raise ValueError("Format invalide : survivants.json doit contenir une liste ou {'mutants': [...]}.")
    return [MutantRecord.model_validate(item) for item in items]


def extract_existing_test_names(test_code: str) -> set[str]:
    """Extrait les noms des fonctions test_* déjà présentes dans un fichier."""
    if not test_code.strip():
        return set()
    try:
        tree = ast.parse(test_code)
    except SyntaxError:
        return set()
    return {
        node.name
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
    }


def verify_test_on_original(candidate_file: Path) -> bool:
    """Vérifie via pytest que le fichier de tests passe sur le code original."""
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", str(candidate_file)],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        print(f"[WARN] Le nouveau test échoue sur le code original :\n{proc.stdout}\n{proc.stderr}")
        return False
    return True


def append_test_to_file(
    target_file: Path,
    response: ReinforcementResponse,
    existing_names: set[str],
    verify_pytest: bool = True,
) -> bool:
    """Ajoute un test de renforcement non dupliqué et valide sur l'original."""
    assert response.test is not None
    if response.test.name in existing_names:
        print(f"[SKIP] Doublon détecté sur le nom de fonction : {response.test.name}")
        return False

    previous_content = target_file.read_text(encoding="utf-8") if target_file.exists() else ""
    top_level_lines = {
        line.strip()
        for line in previous_content.splitlines()
        if line and not line[0].isspace() and line.startswith(("import ", "from "))
    }
    missing_imports = [imp.strip() for imp in response.imports if imp.strip() not in top_level_lines]
    if "Decimal(" in response.test.code and not any("Decimal" in imp for imp in top_level_lines | set(missing_imports)):
        missing_imports.append("from decimal import Decimal")

    addition_lines = [
        "",
        f"# Renforcement mutant {response.mutant_id} ({response.test.target_function}): {response.test.objective}",
        response.test.code.rstrip(),
        "",
    ]
    new_content = previous_content.rstrip() + "\n"
    if missing_imports:
        lines = new_content.splitlines()
        insert_idx = 0
        for idx, line in enumerate(lines):
            if line.startswith(("import ", "from ")):
                insert_idx = idx + 1
        for imp in reversed(missing_imports):
            lines.insert(insert_idx, imp)
        new_content = "\n".join(lines) + "\n"
    new_content += "\n".join(addition_lines)

    target_file.write_text(new_content, encoding="utf-8")
    if verify_pytest and not verify_test_on_original(target_file):
        target_file.write_text(previous_content, encoding="utf-8")
        return False

    existing_names.add(response.test.name)
    return True


def reinforce_mutant(
    client: LLMClient,
    mutant: MutantRecord,
    prompt_template: str,
    existing_tests_code: str,
    replay_file: Optional[Path] = None,
) -> Optional[ReinforcementResponse]:
    """Interroge le LLM sur un mutant survivant (2 essais max si JSON invalide)."""
    module_path = Path(mutant.module)
    if not module_path.exists():
        module_path = Path("src") / f"{module_path.stem}.py"
    if not module_path.exists():
        print(f"[WARN] Module introuvable pour le mutant {mutant.mutant_id} : {mutant.module}")
        return None

    source_code = module_path.read_text(encoding="utf-8")
    base_prompt = prompt_template.format(
        module_name=module_path.stem,
        module_path=module_path.as_posix(),
        source_code=source_code,
        mutant_id=mutant.mutant_id,
        mutant_diff=mutant.diff,
        existing_tests=existing_tests_code or "# Aucun test existant",
    )

    last_error = ""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        prompt_to_send = base_prompt
        if attempt > 1:
            prompt_to_send = (
                f"{base_prompt}\n\n"
                f"ATTENTION : ta réponse précédente n'était pas conforme au schéma JSON.\n"
                f"Erreur : {last_error}\n"
                f"Renvoie UNIQUEMENT un objet JSON valide."
            )

        result: LLMResult = client.complete_json(
            prompt=prompt_to_send,
            tag=f"reinforce_{module_path.stem}_{mutant.mutant_id}_try{attempt}",
            metadata={
                "mode": "reinforce",
                "module_name": module_path.stem,
                "mutant_id": mutant.mutant_id,
                "attempt": attempt,
            },
            replay_file=replay_file if attempt == 1 else None,
        )

        json_text = extract_json_text(result.raw_text)
        try:
            parsed = json.loads(json_text)
            return ReinforcementResponse.model_validate(parsed)
        except (json.JSONDecodeError, ValidationError) as exc:
            last_error = str(exc)
            print(
                f"[WARN] Mutant {mutant.mutant_id} (essai {attempt}/{MAX_ATTEMPTS}) "
                f"JSON invalide : {last_error}"
            )
            if replay_file is not None:
                break
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Renforcement des tests pytest à partir de survivants.json.")
    parser.add_argument("--survivors", default="results/survivants.json", help="Chemin vers survivants.json.")
    parser.add_argument("--prompt", default="prompts/R-v1.txt", help="Chemin vers le prompt de renforcement.")
    parser.add_argument("--tests-dir", default="tests_generated/v0", help="Dossier de la suite de départ.")
    parser.add_argument("--out-dir", default="tests_generated/iter1", help="Dossier de sortie renforcé.")
    parser.add_argument("--limit", type=int, default=20, help="Limiter le nombre de mutants traités (0 = illimité, défaut: 20).")
    parser.add_argument("--no-verify", action="store_true", help="Ne pas exécuter pytest sur l'original après ajout.")
    parser.add_argument("--provider", default=None, help="Override LLM_PROVIDER (ex: mock, gemini, groq, ollama).")
    parser.add_argument("--model", default=None, help="Override LLM_MODEL.")
    parser.add_argument("--replay", default=None, help="Fichier brut prompts/raw/*.json à rejouer sans appel API.")
    args = parser.parse_args()

    survivors_path = Path(args.survivors)
    if not survivors_path.exists():
        print(f"[ERREUR] Fichier introuvable : {survivors_path}")
        return 1

    mutants = load_survivors(survivors_path)
    if args.limit and args.limit > 0:
        mutants = mutants[: args.limit]

    prompt_template = Path(args.prompt).read_text(encoding="utf-8")
    tests_dir = Path(args.tests_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if tests_dir.exists() and tests_dir.resolve() != out_dir.resolve():
        for test_file in tests_dir.glob("test_*.py"):
            shutil.copy2(test_file, out_dir / test_file.name)

    client = LLMClient(provider=args.provider, model=args.model)
    replay_path = Path(args.replay) if args.replay else None

    stats = {"added": 0, "equivalent": 0, "skipped_or_failed": 0}
    existing_by_file: dict[Path, set[str]] = {}

    for idx, mutant in enumerate(mutants, start=1):
        print(f"[{idx}/{len(mutants)}] Traitement de {mutant.mutant_id} ({mutant.module})...", flush=True)
        mod_stem = Path(mutant.module).stem
        target_file = out_dir / f"test_{mod_stem}.py"
        if target_file not in existing_by_file:
            content = target_file.read_text(encoding="utf-8") if target_file.exists() else ""
            existing_by_file[target_file] = extract_existing_test_names(content)

        existing_code = target_file.read_text(encoding="utf-8") if target_file.exists() else ""
        response = reinforce_mutant(
            client=client,
            mutant=mutant,
            prompt_template=prompt_template,
            existing_tests_code=existing_code,
            replay_file=replay_path,
        )
        if response is None:
            stats["skipped_or_failed"] += 1
            continue

        if response.status == "equivalent":
            stats["equivalent"] += 1
            print(f"[EQUIV] {mutant.mutant_id} : {response.analysis}")
            continue

        added = append_test_to_file(
            target_file=target_file,
            response=response,
            existing_names=existing_by_file[target_file],
            verify_pytest=not args.no_verify,
        )
        if added:
            stats["added"] += 1
            print(f"[ADD] {mutant.mutant_id} -> {response.test.name} dans {target_file.as_posix()}")
        else:
            stats["skipped_or_failed"] += 1

    print(
        f"Résumé renforcement : {stats['added']} test(s) ajouté(s), "
        f"{stats['equivalent']} équivalent(s), {stats['skipped_or_failed']} ignoré(s)/échoué(s)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
