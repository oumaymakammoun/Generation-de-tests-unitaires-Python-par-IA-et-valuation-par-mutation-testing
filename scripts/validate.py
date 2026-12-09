"""Validation des suites de tests générées (Semaine 2 - Membre B).

Exécute pytest 3 fois sur le code original et classe chaque test :
- valide : passe sur les 3 exécutions
- assertion_fausse : échoue avec AssertionError
- erreur_import_syntaxe : erreur de syntaxe AST ou d'import/collection
- instable : résultat non déterministe sur les 3 exécutions
- erreur_execution : autre erreur à l'exécution
"""

from __future__ import annotations

import argparse
import ast
import csv
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory


CATEGORIES = (
    "valide",
    "assertion_fausse",
    "erreur_import_syntaxe",
    "instable",
    "erreur_execution",
)


def check_syntax_errors(test_files: list[Path]) -> dict[Path, str]:
    """Vérifie la syntaxe Python de chaque fichier de test via ast.parse."""
    errors: dict[Path, str] = {}
    for path in test_files:
        try:
            source = path.read_text(encoding="utf-8")
            ast.parse(source, filename=str(path))
        except SyntaxError as exc:
            errors[path] = f"SyntaxError ligne {exc.lineno}: {exc.msg}"
    return errors


def discover_test_files(tests_dir: Path) -> list[Path]:
    """Retourne la liste triée des fichiers test_*.py dans tests_dir."""
    if not tests_dir.exists():
        return []
    return sorted(p for p in tests_dir.rglob("test_*.py") if p.is_file())


def run_pytest_once(target: Path, junit_xml: Path, python_exe: str) -> tuple[int, str]:
    """Exécute pytest sur target avec export JUnit XML."""
    cmd = [
        python_exe,
        "-m",
        "pytest",
        str(target),
        f"--junitxml={junit_xml}",
        "-q",
        "--tb=short",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    output = (proc.stdout or "") + "\n" + (proc.stderr or "")
    return proc.returncode, output


def parse_junit_results(junit_xml: Path) -> dict[str, tuple[str, str]]:
    """Parse un fichier JUnit XML et retourne {test_id: (status, detail)}."""
    results: dict[str, tuple[str, str]] = {}
    if not junit_xml.exists():
        return results

    tree = ET.parse(junit_xml)
    root = tree.getroot()
    for testcase in root.iter("testcase"):
        classname = testcase.attrib.get("classname", "")
        name = testcase.attrib.get("name", "")
        test_id = f"{classname}::{name}" if classname else name

        failure = testcase.find("failure")
        error = testcase.find("error")
        skipped = testcase.find("skipped")

        if failure is not None:
            msg = failure.attrib.get("message", "") or (failure.text or "")
            if "AssertionError" in msg or "assert " in msg or "AssertionError" in (failure.text or ""):
                results[test_id] = ("assertion_fausse", msg.splitlines()[0] if msg else "AssertionError")
            else:
                results[test_id] = ("assertion_fausse", msg.splitlines()[0] if msg else "Failure")
        elif error is not None:
            msg = error.attrib.get("message", "") or (error.text or "")
            if any(k in msg or k in (error.text or "") for k in ("ImportError", "ModuleNotFoundError", "SyntaxError", "IndentationError", "collection")):
                results[test_id] = ("erreur_import_syntaxe", msg.splitlines()[0] if msg else "Import/Syntax error")
            else:
                results[test_id] = ("erreur_execution", msg.splitlines()[0] if msg else "Runtime error")
        elif skipped is not None:
            results[test_id] = ("erreur_execution", "Skipped")
        else:
            results[test_id] = ("valide", "")
    return results


def read_json_validity_rate(stats_csv: Path) -> tuple[int, int, float | None]:
    """Lit prompts/raw/generation_stats.csv pour calculer le taux de JSON valide."""
    if not stats_csv.exists():
        return 0, 0, None
    total = 0
    valid = 0
    with stats_csv.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            total += 1
            val = str(row.get("json_valid", "")).strip().lower()
            if val in {"true", "1", "yes", "oui"}:
                valid += 1
    if total == 0:
        return 0, 0, None
    return valid, total, round(100.0 * valid / total, 2)


def validate_suite(
    tests_dir: Path,
    runs: int = 3,
    python_exe: str = sys.executable,
    stats_csv: Path = Path("prompts/raw/generation_stats.csv"),
    out_csv: Path | None = None,
) -> dict[str, object]:
    """Valide tous les tests d'un dossier sur `runs` exécutions."""
    test_files = discover_test_files(tests_dir)
    if not test_files:
        raise FileNotFoundError(f"Aucun fichier test_*.py trouvé dans {tests_dir}")

    syntax_errors = check_syntax_errors(test_files)
    valid_files = [f for f in test_files if f not in syntax_errors]

    per_test_runs: dict[str, list[tuple[str, str]]] = defaultdict(list)

    with TemporaryDirectory() as tmpdir:
        for file_path in valid_files:
            for run_idx in range(1, runs + 1):
                xml_path = Path(tmpdir) / f"{file_path.stem}_run{run_idx}.xml"
                _, output = run_pytest_once(file_path, xml_path, python_exe)
                parsed = parse_junit_results(xml_path)
                if not parsed:
                    per_test_runs[f"{file_path}::<collection>"] .append(
                        ("erreur_import_syntaxe", output.strip().splitlines()[-1] if output.strip() else "Erreur de collection pytest")
                    )
                else:
                    for test_id, res in parsed.items():
                        per_test_runs[test_id].append(res)

    classified: list[dict[str, str]] = []
    for bad_file, err_msg in syntax_errors.items():
        classified.append({
            "test_id": f"{bad_file}::<syntax>",
            "category": "erreur_import_syntaxe",
            "detail": err_msg,
        })

    for test_id, outcomes in sorted(per_test_runs.items()):
        statuses = [s for s, _ in outcomes]
        unique_statuses = set(statuses)
        if len(unique_statuses) > 1:
            category = "instable"
            detail = f"Résultats variables sur {runs} runs: {statuses}"
        else:
            category = statuses[0]
            detail = outcomes[0][1]
        classified.append({
            "test_id": test_id,
            "category": category,
            "detail": detail,
        })

    counts = Counter(item["category"] for item in classified)
    total_tests = len(classified)
    valide_count = counts.get("valide", 0)
    taux_valides = round(100.0 * valide_count / total_tests, 2) if total_tests else 0.0

    json_valid, json_total, taux_json = read_json_validity_rate(stats_csv)

    if out_csv is not None:
        out_csv.parent.mkdir(parents=True, exist_ok=True)
        with out_csv.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=["test_id", "category", "detail"])
            writer.writeheader()
            writer.writerows(classified)

    return {
        "tests_dir": str(tests_dir),
        "runs": runs,
        "total_tests": total_tests,
        "counts": {cat: counts.get(cat, 0) for cat in CATEGORIES},
        "taux_tests_valides_pct": taux_valides,
        "json_valid": json_valid,
        "json_total": json_total,
        "taux_json_valide_pct": taux_json,
        "details": classified,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Valider une suite de tests pytest (3 exécutions).")
    parser.add_argument("--tests-dir", default="tests_generated/v0", help="Dossier contenant les tests.")
    parser.add_argument("--runs", type=int, default=3, help="Nombre d'exécutions pour détecter l'instabilité.")
    parser.add_argument("--python", default=sys.executable, help="Interpréteur Python à utiliser.")
    parser.add_argument("--stats-csv", default="prompts/raw/generation_stats.csv", help="CSV de stats JSON de A.")
    parser.add_argument("--out", default="results/validation_report.csv", help="Chemin du rapport CSV détaillé.")
    parser.add_argument("--json-out", default=None, help="Chemin optionnel pour le résumé JSON.")
    args = parser.parse_args()

    summary = validate_suite(
        tests_dir=Path(args.tests_dir),
        runs=args.runs,
        python_exe=args.python,
        stats_csv=Path(args.stats_csv),
        out_csv=Path(args.out) if args.out else None,
    )

    print(f"=== Validation : {summary['tests_dir']} ({summary['runs']} exécutions) ===")
    print(f"Total tests analysés : {summary['total_tests']}")
    for cat, count in summary["counts"].items():
        print(f"  - {cat:24s} : {count}")
    print(f"Taux de tests valides      : {summary['taux_tests_valides_pct']}%")
    if summary["taux_json_valide_pct"] is not None:
        print(f"Taux de JSON valide (LLM)  : {summary['taux_json_valide_pct']}% ({summary['json_valid']}/{summary['json_total']})")
    else:
        print("Taux de JSON valide (LLM)  : N/A (stats non trouvées)")

    if args.json_out:
        json_path = Path(args.json_out)
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    return 0 if summary["counts"]["valide"] == summary["total_tests"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
