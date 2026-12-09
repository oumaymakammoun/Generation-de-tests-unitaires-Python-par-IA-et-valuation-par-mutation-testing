"""Mesure de la couverture (lignes & branches) et du mutation testing.

Supporte :
- `mutmut` (Linux / WSL)
- `cosmic-ray` (Windows natif, zéro WSL)

Produit les fichiers CSV attendus par le contrat de fichiers :
- results/avant.csv
- results/iter1.csv
- results/iter2.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory


CSV_FIELDS = [
    "iteration",
    "module",
    "tests_total",
    "tests_valides",
    "line_cov_pct",
    "branch_cov_pct",
    "mutants_total",
    "mutants_killed",
    "mutants_survived",
    "mutants_timeout",
    "mutation_score_pct",
    "duration_cov_s",
    "duration_mutmut_s",
]

DEFAULT_CR_SESSION = Path(".cosmic-ray-session.sqlite")


def discover_src_modules(src_dir: Path) -> list[Path]:
    """Retourne les modules Python de src/ (hors __init__.py)."""
    if not src_dir.exists():
        return []
    return sorted(
        p for p in src_dir.glob("*.py")
        if p.is_file() and p.name != "__init__.py"
    )


def run_pytest_coverage(
    tests_dir: Path,
    src_dir: Path,
    python_exe: str,
) -> tuple[dict[str, dict[str, float]], dict[str, int], float]:
    """Exécute pytest avec pytest-cov (lignes + branches) et retourne les métriques par module."""
    start = time.perf_counter()
    with TemporaryDirectory() as tmpdir:
        cov_json = Path(tmpdir) / "coverage.json"
        cmd = [
            python_exe,
            "-m",
            "pytest",
            str(tests_dir),
            f"--cov={src_dir}",
            "--cov-branch",
            f"--cov-report=json:{cov_json}",
            "-q",
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        duration = round(time.perf_counter() - start, 2)

        output = (proc.stdout or "") + "\n" + (proc.stderr or "")
        passed = _extract_count(output, r"(\d+)\s+passed")
        failed = _extract_count(output, r"(\d+)\s+failed")
        errors = _extract_count(output, r"(\d+)\s+error")
        tests_stats = {
            "tests_total": passed + failed + errors,
            "tests_valides": passed,
        }

        cov_by_module: dict[str, dict[str, float]] = {}
        if cov_json.exists():
            data = json.loads(cov_json.read_text(encoding="utf-8"))
            files = data.get("files", {})
            for raw_path, info in files.items():
                norm = raw_path.replace("\\", "/")
                if norm.endswith("__init__.py"):
                    continue
                summary = info.get("summary", {})
                num_stmts = summary.get("num_statements", 0)
                cov_lines = summary.get("covered_lines", 0)
                num_branches = summary.get("num_branches", 0)
                cov_branches = summary.get("covered_branches", 0)

                line_pct = round(100.0 * cov_lines / num_stmts, 2) if num_stmts else 100.0
                branch_pct = round(100.0 * cov_branches / num_branches, 2) if num_branches else 100.0

                mod_key = _normalize_module_key(norm, src_dir)
                cov_by_module[mod_key] = {
                    "num_statements": float(num_stmts),
                    "covered_lines": float(cov_lines),
                    "num_branches": float(num_branches),
                    "covered_branches": float(cov_branches),
                    "line_cov_pct": line_pct,
                    "branch_cov_pct": branch_pct,
                }
        return cov_by_module, tests_stats, duration


def _normalize_module_key(path_str: str, src_dir: Path) -> str:
    src_name = src_dir.name.strip("/")
    marker = f"{src_name}/"
    idx = path_str.find(marker)
    if idx != -1:
        return path_str[idx:]
    return f"{src_name}/{Path(path_str).name}"


def _extract_count(text: str, pattern: str) -> int:
    match = re.search(pattern, text)
    return int(match.group(1)) if match else 0


def _find_tool(name: str, python_exe: str) -> str | None:
    exe = shutil.which(name)
    if exe:
        return exe
    for suffix in ("", ".exe"):
        candidate = Path(python_exe).parent / f"{name}{suffix}"
        if candidate.exists():
            return str(candidate)
    return None


def _detect_mutmut_version(mutmut_exe: str) -> int:
    proc = subprocess.run([mutmut_exe, "--version"], capture_output=True, text=True, check=False)
    out = (proc.stdout or "") + (proc.stderr or "")
    match = re.search(r"(\d+)\.", out)
    return int(match.group(1)) if match else 3


def _map_mutant_to_module(mutant_id: str, modules: list[str]) -> str:
    """Associe un identifiant de mutant (ex: src.comptes.x_...__mutmut_1) au module src/comptes.py."""
    for mod in modules:
        stem = Path(mod).stem
        dotted = f"src.{stem}."
        if mutant_id.startswith(dotted) or f".{stem}." in mutant_id or f"/{stem}.py" in mutant_id:
            return mod
    return "TOTAL"


def run_mutmut(
    tests_dir: Path,
    src_modules: list[str],
    python_exe: str,
) -> tuple[dict[str, dict[str, int]], float, bool]:
    """Exécute mutmut (v2 ou v3) si disponible et retourne les stats par module."""
    mutmut_exe = _find_tool("mutmut", python_exe)
    if not mutmut_exe or sys.platform == "win32":
        return {}, 0.0, False

    version = _detect_mutmut_version(mutmut_exe)
    start = time.perf_counter()

    if version >= 3:
        mutants_dir = Path("mutants")
        if mutants_dir.exists():
            shutil.rmtree(mutants_dir, ignore_errors=True)
        subprocess.run([mutmut_exe, "run"], capture_output=True, text=True, check=False)
        res_proc = subprocess.run([mutmut_exe, "results"], capture_output=True, text=True, check=False)
    else:
        cache_file = Path(".mutmut-cache")
        if cache_file.exists():
            cache_file.unlink()
        runner = f"{python_exe} -m pytest -x --assert=plain {tests_dir}"
        subprocess.run(
            [mutmut_exe, "run", "--paths-to-mutate=src", f"--tests-dir={tests_dir}", f"--runner={runner}"],
            capture_output=True,
            text=True,
            check=False,
        )
        res_proc = subprocess.run([mutmut_exe, "results"], capture_output=True, text=True, check=False)

    duration = round(time.perf_counter() - start, 2)
    output = (res_proc.stdout or "") + "\n" + (res_proc.stderr or "")
    stats = parse_mutmut_results(output, src_modules)
    return stats, duration, True


def parse_mutmut_results(output: str, src_modules: list[str]) -> dict[str, dict[str, int]]:
    """Parse la sortie de `mutmut results` (v3 par ligne ou v2 agrégé)."""
    per_mod: dict[str, dict[str, int]] = defaultdict(
        lambda: {"total": 0, "killed": 0, "survived": 0, "timeout": 0}
    )

    line_pattern = re.compile(r"^\s*([^\s:]+)\s*:\s*(killed|survived|timeout|suspicious|not checked|skipped)\b", re.IGNORECASE)
    matched_v3 = False
    for line in output.splitlines():
        m = line_pattern.match(line)
        if not m:
            continue
        matched_v3 = True
        mutant_id = m.group(1).strip()
        status = m.group(2).strip().lower()
        mod = _map_mutant_to_module(mutant_id, src_modules)
        per_mod[mod]["total"] += 1
        if status == "killed":
            per_mod[mod]["killed"] += 1
        elif status == "survived":
            per_mod[mod]["survived"] += 1
        elif status in {"timeout", "suspicious"}:
            per_mod[mod]["timeout"] += 1

    if matched_v3:
        return dict(per_mod)

    killed_m = re.search(r"Killed.*?\((\d+)\)", output)
    survived_m = re.search(r"Survived.*?\((\d+)\)", output)
    timeout_m = re.search(r"Timeout.*?\((\d+)\)", output)
    killed = int(killed_m.group(1)) if killed_m else 0
    survived = int(survived_m.group(1)) if survived_m else 0
    timeout = int(timeout_m.group(1)) if timeout_m else 0
    total = killed + survived + timeout
    if total > 0:
        per_mod["TOTAL"] = {
            "total": total,
            "killed": killed,
            "survived": survived,
            "timeout": timeout,
        }
    return dict(per_mod)


def run_cosmic_ray(
    tests_dir: Path,
    src_dir: Path,
    src_modules: list[str],
    python_exe: str,
    session_path: Path = DEFAULT_CR_SESSION,
    timeout_s: float = 10.0,
) -> tuple[dict[str, dict[str, int]], float, bool]:
    """Exécute cosmic-ray (Windows natif) et retourne les stats par module."""
    cr_exe = _find_tool("cosmic-ray", python_exe)
    if not cr_exe:
        return {}, 0.0, False

    py_posix = Path(python_exe).resolve().as_posix()
    tests_posix = tests_dir.as_posix()
    src_posix = src_dir.as_posix()

    toml_content = (
        "[cosmic-ray]\n"
        f'module-path = "{src_posix}"\n'
        f"timeout = {timeout_s}\n"
        'excluded-modules = ["*__init__.py"]\n'
        f'test-command = "{py_posix} -m pytest {tests_posix} -q -x"\n\n'
        "[cosmic-ray.distributor]\n"
        'name = "local"\n'
    )

    start = time.perf_counter()
    if session_path.exists():
        session_path.unlink()

    with TemporaryDirectory() as tmpdir:
        cfg_path = Path(tmpdir) / "cosmic-ray.toml"
        cfg_path.write_text(toml_content, encoding="utf-8")

        subprocess.run([cr_exe, "init", str(cfg_path), str(session_path)], capture_output=True, text=True, check=False)
        subprocess.run([cr_exe, "exec", str(cfg_path), str(session_path)], capture_output=True, text=True, check=False)

    duration = round(time.perf_counter() - start, 2)
    dump_proc = subprocess.run([cr_exe, "dump", str(session_path)], capture_output=True, text=True, check=False)
    stats = parse_cosmic_ray_dump(dump_proc.stdout or "", src_dir, src_modules)
    return stats, duration, True


def parse_cosmic_ray_dump(
    dump_stdout: str,
    src_dir: Path,
    src_modules: list[str],
) -> dict[str, dict[str, int]]:
    """Parse la sortie JSONL de `cosmic-ray dump`."""
    per_mod: dict[str, dict[str, int]] = defaultdict(
        lambda: {"total": 0, "killed": 0, "survived": 0, "timeout": 0}
    )

    for line in dump_stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            job, result = json.loads(line)
        except (ValueError, TypeError):
            continue

        mutations = job.get("mutations") or []
        raw_mod = mutations[0].get("module_path", "") if mutations else ""
        mod = _normalize_module_key(raw_mod.replace("\\", "/"), src_dir)
        if mod not in src_modules:
            mod = _map_mutant_to_module(mod, src_modules)

        test_outcome = str(result.get("test_outcome", "")).lower()
        worker_outcome = str(result.get("worker_outcome", "")).lower()

        per_mod[mod]["total"] += 1
        if test_outcome == "killed":
            per_mod[mod]["killed"] += 1
        elif test_outcome == "survived":
            per_mod[mod]["survived"] += 1
        elif worker_outcome == "timeout" or test_outcome == "incompetent":
            per_mod[mod]["timeout"] += 1

    return dict(per_mod)


def measure(
    tests_dir: Path,
    src_dir: Path,
    out_csv: Path,
    iteration: str,
    python_exe: str = sys.executable,
    skip_mutmut: bool = False,
    engine: str = "auto",
) -> list[dict[str, object]]:
    """Exécute les mesures et écrit le CSV de résultats."""
    src_files = discover_src_modules(src_dir)
    src_modules = [f"{src_dir.name}/{p.name}" for p in src_files]

    cov_by_module, tests_stats, dur_cov = run_pytest_coverage(tests_dir, src_dir, python_exe)

    mut_stats: dict[str, dict[str, int]] = {}
    dur_mut = 0.0
    mut_ran = False

    if not skip_mutmut:
        chosen = engine
        if chosen == "auto":
            chosen = "cosmic-ray" if sys.platform == "win32" else "mutmut"

        if chosen == "cosmic-ray":
            mut_stats, dur_mut, mut_ran = run_cosmic_ray(tests_dir, src_dir, src_modules, python_exe)
        else:
            mut_stats, dur_mut, mut_ran = run_mutmut(tests_dir, src_modules, python_exe)

        if not mut_ran:
            print(
                f"[AVERTISSEMENT] Moteur '{chosen}' indisponible. Seule la couverture pytest-cov a été mesurée.",
                file=sys.stderr,
            )

    rows: list[dict[str, object]] = []
    tot_stmts = 0.0
    tot_cov_lines = 0.0
    tot_branches = 0.0
    tot_cov_branches = 0.0
    tot_mut = 0
    tot_killed = 0
    tot_survived = 0
    tot_timeout = 0

    for mod in src_modules:
        c = cov_by_module.get(mod, {})
        tot_stmts += c.get("num_statements", 0.0)
        tot_cov_lines += c.get("covered_lines", 0.0)
        tot_branches += c.get("num_branches", 0.0)
        tot_cov_branches += c.get("covered_branches", 0.0)

        m = mut_stats.get(mod, {"total": 0, "killed": 0, "survived": 0, "timeout": 0})
        tot_mut += m["total"]
        tot_killed += m["killed"]
        tot_survived += m["survived"]
        tot_timeout += m["timeout"]

        m_score = round(100.0 * m["killed"] / m["total"], 2) if m["total"] else ""

        rows.append({
            "iteration": iteration,
            "module": mod,
            "tests_total": tests_stats["tests_total"],
            "tests_valides": tests_stats["tests_valides"],
            "line_cov_pct": c.get("line_cov_pct", 0.0),
            "branch_cov_pct": c.get("branch_cov_pct", 0.0),
            "mutants_total": m["total"] if mut_ran else "",
            "mutants_killed": m["killed"] if mut_ran else "",
            "mutants_survived": m["survived"] if mut_ran else "",
            "mutants_timeout": m["timeout"] if mut_ran else "",
            "mutation_score_pct": m_score,
            "duration_cov_s": dur_cov,
            "duration_mutmut_s": dur_mut if mut_ran else "",
        })

    if mut_ran and "TOTAL" in mut_stats and tot_mut == 0:
        agg = mut_stats["TOTAL"]
        tot_mut = agg["total"]
        tot_killed = agg["killed"]
        tot_survived = agg["survived"]
        tot_timeout = agg["timeout"]

    global_line_pct = round(100.0 * tot_cov_lines / tot_stmts, 2) if tot_stmts else 0.0
    global_branch_pct = round(100.0 * tot_cov_branches / tot_branches, 2) if tot_branches else 0.0
    global_m_score = round(100.0 * tot_killed / tot_mut, 2) if tot_mut else ""

    rows.append({
        "iteration": iteration,
        "module": "TOTAL",
        "tests_total": tests_stats["tests_total"],
        "tests_valides": tests_stats["tests_valides"],
        "line_cov_pct": global_line_pct,
        "branch_cov_pct": global_branch_pct,
        "mutants_total": tot_mut if mut_ran else "",
        "mutants_killed": tot_killed if mut_ran else "",
        "mutants_survived": tot_survived if mut_ran else "",
        "mutants_timeout": tot_timeout if mut_ran else "",
        "mutation_score_pct": global_m_score,
        "duration_cov_s": dur_cov,
        "duration_mutmut_s": dur_mut if mut_ran else "",
    })

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Mesurer couverture (pytest-cov) et mutation score.")
    parser.add_argument("--tests-dir", default="tests_generated/v0", help="Dossier de tests à évaluer.")
    parser.add_argument("--src-dir", default="src", help="Dossier du code source sous test.")
    parser.add_argument("--iteration", default="avant", help="Nom de l'itération (smoke, avant, iter1, iter2).")
    parser.add_argument("--out", default="results/avant.csv", help="Fichier CSV de sortie.")
    parser.add_argument("--python", default=sys.executable, help="Interpréteur Python à utiliser.")
    parser.add_argument("--engine", choices=("auto", "mutmut", "cosmic-ray"), default="auto", help="Moteur de mutation.")
    parser.add_argument("--skip-mutmut", action="store_true", help="Ignorer le mutation testing (couverture seule).")
    args = parser.parse_args()

    rows = measure(
        tests_dir=Path(args.tests_dir),
        src_dir=Path(args.src_dir),
        out_csv=Path(args.out),
        iteration=args.iteration,
        python_exe=args.python,
        skip_mutmut=args.skip_mutmut,
        engine=args.engine,
    )

    print(f"=== Mesure ({args.iteration}) -> {args.out} ===")
    for row in rows:
        print(
            f"  {str(row['module']):18s} | tests={row['tests_valides']}/{row['tests_total']} "
            f"| lines={row['line_cov_pct']}% | branches={row['branch_cov_pct']}% "
            f"| mut={row['mutants_killed']}/{row['mutants_total']} ({row['mutation_score_pct']}%)"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
