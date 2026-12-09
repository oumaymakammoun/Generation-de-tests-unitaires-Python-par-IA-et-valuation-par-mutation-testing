"""Script de génération de tests unitaires pytest par LLM (Membre A - côté IA).

Usage typique :
  python scripts/generate.py --prompt G-v2 --module src/comptes.py
  python scripts/generate.py --prompt G-v1 --run 1 --keep-runs
  python scripts/generate.py --replay prompts/raw/<fichier>.json --module src/comptes.py
"""

from __future__ import annotations

import argparse
import ast
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from pydantic import ValidationError

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.llm_client import DEFAULT_RAW_DIR, LLMClient, LLMResult, extract_json_text
from scripts.schemas import GenerationSuiteResponse

MAX_ATTEMPTS = 2
STATS_CSV = DEFAULT_RAW_DIR / "generation_stats.csv"


def discover_modules(src_dir: Path) -> list[Path]:
    """Retourne les modules Python non vides dans src/ (hors __init__.py)."""
    modules: list[Path] = []
    for path in sorted(src_dir.glob("*.py")):
        if path.name == "__init__.py":
            continue
        content = path.read_text(encoding="utf-8", errors="ignore").strip()
        if content:
            modules.append(path)
    return modules


def strip_docstrings(source_code: str) -> str:
    """Retire les docstrings pour la variante G-v1 (code seul)."""
    tree = ast.parse(source_code)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if (
                node.body
                and isinstance(node.body[0], ast.Expr)
                and isinstance(node.body[0].value, ast.Constant)
                and isinstance(node.body[0].value.value, str)
            ):
                node.body.pop(0)
    return ast.unparse(tree)


def resolve_prompt_path(prompt_arg: str) -> Path:
    """Résout un nom de variante ('G-v1', 'G-v2') ou un chemin de fichier prompt."""
    candidate = Path(prompt_arg)
    if candidate.exists():
        return candidate
    in_prompts = Path("prompts") / f"{prompt_arg}.txt"
    if in_prompts.exists():
        return in_prompts
    raise FileNotFoundError(f"Prompt introuvable : {prompt_arg}")


def render_test_file(suite: GenerationSuiteResponse, variant: str, run_id: int) -> str:
    """Formate une suite validée par Pydantic en fichier Python pytest."""
    lines: list[str] = [
        f'"""Tests générés automatiquement pour src/{suite.module_name}.py ({variant}, run {run_id})."""',
        "",
    ]
    seen_imports: set[str] = set()
    for imp in suite.imports:
        if imp not in seen_imports:
            lines.append(imp)
            seen_imports.add(imp)
    if "import pytest" not in seen_imports:
        lines.insert(2, "import pytest")

    lines.append("")
    lines.append("")
    for test in suite.tests:
        lines.append(f"# Objectif ({test.target_function}): {test.objective}")
        lines.append(test.code.rstrip())
        lines.append("")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def append_stats(row: dict[str, object]) -> None:
    """Enregistre les métriques de génération (tokens, durée, validité JSON)."""
    STATS_CSV.parent.mkdir(parents=True, exist_ok=True)
    file_exists = STATS_CSV.exists() and STATS_CSV.stat().st_size > 0
    fieldnames = [
        "timestamp_utc",
        "module",
        "variant",
        "run",
        "provider",
        "model",
        "attempts",
        "json_valid",
        "num_tests",
        "prompt_tokens",
        "completion_tokens",
        "total_tokens",
        "duration_seconds",
        "raw_file",
    ]
    with STATS_CSV.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)


def generate_for_module(
    client: LLMClient,
    module_path: Path,
    prompt_path: Path,
    variant_name: str,
    run_id: int,
    out_dir: Path,
    keep_runs: bool = False,
    replay_file: Optional[Path] = None,
) -> tuple[bool, Optional[Path]]:
    """Génère et valide la suite de tests pour un module (2 essais max si JSON invalide)."""
    raw_source = module_path.read_text(encoding="utf-8")
    module_name = module_path.stem
    source_for_prompt = strip_docstrings(raw_source) if variant_name.lower() == "g-v1" else raw_source

    template = prompt_path.read_text(encoding="utf-8")
    base_prompt = template.format(
        module_name=module_name,
        module_path=module_path.as_posix(),
        source_code=source_for_prompt,
    )

    last_error = ""
    last_result: Optional[LLMResult] = None
    suite: Optional[GenerationSuiteResponse] = None
    attempts_used = 0

    for attempt in range(1, MAX_ATTEMPTS + 1):
        attempts_used = attempt
        prompt_to_send = base_prompt
        if attempt > 1:
            prompt_to_send = (
                f"{base_prompt}\n\n"
                f"ATTENTION : ta réponse précédente n'était pas un JSON valide conforme au schéma.\n"
                f"Erreur détectée : {last_error}\n"
                f"Corrige et renvoie UNIQUEMENT un objet JSON valide."
            )

        tag = f"gen_{variant_name}_{module_name}_run{run_id}_try{attempt}"
        last_result = client.complete_json(
            prompt=prompt_to_send,
            tag=tag,
            metadata={
                "mode": "generate",
                "module_name": module_name,
                "variant": variant_name,
                "run": run_id,
                "attempt": attempt,
            },
            replay_file=replay_file if attempt == 1 else None,
        )

        json_text = extract_json_text(last_result.raw_text)
        try:
            parsed = json.loads(json_text)
            suite = GenerationSuiteResponse.model_validate(parsed)
            break
        except (json.JSONDecodeError, ValidationError) as exc:
            last_error = str(exc)
            print(
                f"[WARN] {module_name} ({variant_name} run {run_id}, essai {attempt}/{MAX_ATTEMPTS}) "
                f"JSON invalide : {last_error}"
            )
            if replay_file is not None:
                break

    out_path: Optional[Path] = None
    if suite is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        filename = (
            f"test_{module_name}_{variant_name}_run{run_id}.py"
            if keep_runs
            else f"test_{module_name}.py"
        )
        out_path = out_dir / filename
        out_path.write_text(render_test_file(suite, variant_name, run_id), encoding="utf-8")
        print(
            f"[OK] {out_path.as_posix()} : {len(suite.tests)} tests générés "
            f"(essai {attempts_used}/{MAX_ATTEMPTS}, {last_result.duration_seconds if last_result else 0}s)"
        )
    else:
        print(f"[FAIL] Échec de génération pour {module_name} après {attempts_used} essai(s).")

    if last_result is not None:
        append_stats(
            {
                "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "module": module_name,
                "variant": variant_name,
                "run": run_id,
                "provider": last_result.provider,
                "model": last_result.model,
                "attempts": attempts_used,
                "json_valid": suite is not None,
                "num_tests": len(suite.tests) if suite else 0,
                "prompt_tokens": last_result.prompt_tokens,
                "completion_tokens": last_result.completion_tokens,
                "total_tokens": last_result.total_tokens,
                "duration_seconds": last_result.duration_seconds,
                "raw_file": last_result.raw_file,
            }
        )

    return (suite is not None), out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Génération de tests unitaires pytest par LLM.")
    parser.add_argument("--prompt", default="G-v2", help="Variante (G-v1, G-v2) ou chemin vers le prompt.")
    parser.add_argument("--module", default=None, help="Chemin d'un module spécifique (sinon tous dans src/).")
    parser.add_argument("--run", type=int, default=1, help="Numéro du run (1 ou 2).")
    parser.add_argument("--out-dir", default="tests_generated/v0", help="Dossier de sortie des tests.")
    parser.add_argument("--keep-runs", action="store_true", help="Inclure variante et run dans le nom du fichier.")
    parser.add_argument("--provider", default=None, help="Override LLM_PROVIDER (ex: mock, gemini, groq, ollama).")
    parser.add_argument("--model", default=None, help="Override LLM_MODEL.")
    parser.add_argument("--replay", default=None, help="Fichier brut prompts/raw/*.json à rejouer sans appel API.")
    parser.add_argument("--skip-existing", action="store_true", help="Ignorer les modules dont le fichier de test existe déjà.")
    parser.add_argument("--list-models", action="store_true", help="Lister les modèles disponibles sur le provider.")
    args = parser.parse_args()

    if args.list_models:
        client = LLMClient(provider=args.provider, model=args.model)
        for model_id in client.list_models():
            print(model_id)
        return 0

    prompt_path = resolve_prompt_path(args.prompt)
    variant_name = prompt_path.stem
    out_dir = Path(args.out_dir)
    replay_path = Path(args.replay) if args.replay else None

    if args.module:
        modules = [Path(args.module)]
    else:
        modules = discover_modules(Path("src"))

    if not modules:
        print("[ERREUR] Aucun module Python non vide trouvé dans src/.")
        return 1

    client = LLMClient(provider=args.provider, model=args.model)
    success_count = 0
    for mod in modules:
        expected_name = (
            f"test_{mod.stem}_{variant_name}_run{args.run}.py"
            if args.keep_runs
            else f"test_{mod.stem}.py"
        )
        if args.skip_existing and (out_dir / expected_name).exists():
            print(f"[SKIP] {(out_dir / expected_name).as_posix()} existe déjà.")
            success_count += 1
            continue
        ok, _ = generate_for_module(
            client=client,
            module_path=mod,
            prompt_path=prompt_path,
            variant_name=variant_name,
            run_id=args.run,
            out_dir=out_dir,
            keep_runs=args.keep_runs,
            replay_file=replay_path,
        )
        if ok:
            success_count += 1

    print(f"Résumé : {success_count}/{len(modules)} module(s) généré(s) avec succès.")
    return 0 if success_count == len(modules) else 1


if __name__ == "__main__":
    raise SystemExit(main())
