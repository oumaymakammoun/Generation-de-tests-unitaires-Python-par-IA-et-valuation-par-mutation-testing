"""Extraction des mutants survivants vers results/survivants.json (Semaine 3 - Membre B).

Supporte :
- `mutmut` (Linux / WSL)
- `cosmic-ray` (Windows natif via .cosmic-ray-session.sqlite)

Respecte le contrat de fichiers avec scripts/reinforce.py (Membre A) :
{
  "mutants": [
    {"module": "src/...", "mutant_id": "...", "function": "...", "line": 12, "diff": "..."}
  ]
}
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Optional


CATEGORIES_TAXONOMIE = (
    "equivalent",
    "assertion_trop_faible",
    "cas_limite_oublie",
    "branche_non_testee",
)

DEFAULT_CR_SESSION = Path(".cosmic-ray-session.sqlite")


def _find_tool(name: str) -> Optional[str]:
    exe = shutil.which(name)
    if exe:
        return exe
    for suffix in ("", ".exe"):
        candidate = Path(sys.executable).parent / f"{name}{suffix}"
        if candidate.exists():
            return str(candidate)
    return None


def _parse_surviving_ids(results_output: str) -> list[str]:
    """Extrait les identifiants des mutants survivants depuis `mutmut results`."""
    ids: list[str] = []
    for line in results_output.splitlines():
        m = re.match(r"^\s*([^\s:]+)\s*:\s*survived\b", line, re.IGNORECASE)
        if m:
            ids.append(m.group(1).strip())
    if ids:
        return ids

    in_survived = False
    for line in results_output.splitlines():
        if re.search(r"\bSurvived\b", line, re.IGNORECASE):
            in_survived = True
            ids.extend(re.findall(r"\b\d+\b", line.split(")")[-1]))
            continue
        if in_survived:
            if not line.strip() or any(k in line for k in ("Killed", "Timeout", "Suspicious", "Skipped")):
                in_survived = False
            else:
                ids.extend(re.findall(r"\b\d+\b", line))
    return ids


def _infer_module_and_function(mutant_id: str, diff_text: str) -> tuple[str, Optional[str]]:
    """Déduit le chemin du module et le nom de la fonction depuis mutant_id ou le diff."""
    module = ""
    func: Optional[str] = None

    m_diff = re.search(r"^\+\+\+\s+b/([^\s]+)", diff_text, re.MULTILINE)
    if m_diff:
        module = m_diff.group(1).strip().replace("\\", "/")

    m_id = re.match(r"^src\.([^.]+)\.x_(.+?)__mutmut_\d+$", mutant_id)
    if m_id:
        if not module:
            module = f"src/{m_id.group(1)}.py"
        func = m_id.group(2)

    if not module:
        module = "src/unknown.py"
    return module, func


def _extract_first_changed_line(diff_text: str) -> Optional[int]:
    """Extrait le numéro approximatif de la première ligne modifiée dans le diff unifié."""
    m = re.search(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", diff_text)
    if not m:
        return None
    hunk_start = int(m.group(1))
    offset = 0
    in_hunk = False
    for line in diff_text.splitlines():
        if line.startswith("@@"):
            in_hunk = True
            continue
        if not in_hunk:
            continue
        if line.startswith("+") and not line.startswith("+++"):
            return hunk_start + offset
        if not line.startswith("-"):
            offset += 1
    return hunk_start


def _infer_mutation_type(diff_text: str) -> str:
    """Heuristique simple pour catégoriser l'opérateur de mutation (stats Semaine 3)."""
    minus_lines = [l[1:].strip() for l in diff_text.splitlines() if l.startswith("-") and not l.startswith("---")]
    plus_lines = [l[1:].strip() for l in diff_text.splitlines() if l.startswith("+") and not l.startswith("+++")]
    before = " ".join(minus_lines)
    after = " ".join(plus_lines)

    if any(op in before or op in after for op in ("<=", ">=", "==", "!=", "<", ">")):
        return "operateur_comparaison"
    if any(op in before or op in after for op in (" + ", " - ", " * ", " / ", "//", "%")):
        return "operateur_arithmetique"
    if any(kw in before or kw in after for kw in (" and ", " or ", "not ")):
        return "operateur_logique"
    if "True" in before or "False" in before or "None" in before:
        return "constante_booleenne_ou_none"
    if re.search(r"\b\d+(?:\.\d+)?\b", before):
        return "constante_numerique"
    if '"' in before or "'" in before:
        return "chaine_caracteres"
    return "autre"


def _extract_from_mutmut(limit: Optional[int]) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    mutmut_exe = _find_tool("mutmut")
    if not mutmut_exe or sys.platform == "win32":
        raise RuntimeError("mutmut indisponible (utilisez WSL/Linux ou --engine cosmic-ray).")

    res_proc = subprocess.run([mutmut_exe, "results"], capture_output=True, text=True, check=False)
    results_out = (res_proc.stdout or "") + "\n" + (res_proc.stderr or "")
    surviving_ids = _parse_surviving_ids(results_out)
    if limit is not None and limit > 0:
        surviving_ids = surviving_ids[:limit]

    mutants: list[dict[str, object]] = []
    class_rows: list[dict[str, object]] = []
    for mid in surviving_ids:
        show_proc = subprocess.run([mutmut_exe, "show", mid], capture_output=True, text=True, check=False)
        diff_text = (show_proc.stdout or "").strip()
        module, func = _infer_module_and_function(mid, diff_text)
        line_no = _extract_first_changed_line(diff_text)
        mutants.append({
            "module": module,
            "mutant_id": mid,
            "function": func,
            "line": line_no,
            "diff": diff_text,
        })
        class_rows.append({
            "mutant_id": mid,
            "module": module,
            "function": func or "",
            "line": line_no or "",
            "mutation_type": _infer_mutation_type(diff_text),
            "categorie": "A_CLASSER",
            "exemple_commentaire": "",
        })
    return mutants, class_rows


def _extract_from_cosmic_ray(
    session_path: Path,
    limit: Optional[int],
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    cr_exe = _find_tool("cosmic-ray")
    if not cr_exe:
        raise RuntimeError("cosmic-ray introuvable dans l'environnement Python.")
    if not session_path.exists():
        raise FileNotFoundError(f"Session cosmic-ray introuvable : {session_path}. Lancez d'abord measure.py.")

    dump_proc = subprocess.run([cr_exe, "dump", str(session_path)], capture_output=True, text=True, check=False)
    mutants: list[dict[str, object]] = []
    class_rows: list[dict[str, object]] = []

    for line in (dump_proc.stdout or "").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            job, result = json.loads(line)
        except (ValueError, TypeError):
            continue

        if str(result.get("test_outcome", "")).lower() != "survived":
            continue

        job_id = str(job.get("job_id", ""))
        mutations = job.get("mutations") or []
        m0 = mutations[0] if mutations else {}
        module = str(m0.get("module_path", "src/unknown.py")).replace("\\", "/")
        func = m0.get("definition_name")
        start_pos = m0.get("start_pos") or []
        line_no = int(start_pos[0]) if start_pos else None
        op_name = str(m0.get("operator_name", ""))
        diff_text = str(result.get("diff", "")).strip()

        mutant_id = f"cr_{module.replace('/', '.').removesuffix('.py')}_{job_id[:8]}"
        mutants.append({
            "module": module,
            "mutant_id": mutant_id,
            "function": func,
            "line": line_no,
            "diff": diff_text,
        })
        class_rows.append({
            "mutant_id": mutant_id,
            "module": module,
            "function": func or "",
            "line": line_no or "",
            "mutation_type": op_name or _infer_mutation_type(diff_text),
            "categorie": "A_CLASSER",
            "exemple_commentaire": "",
        })
        if limit is not None and limit > 0 and len(mutants) >= limit:
            break

    return mutants, class_rows


def extract_survivors(
    out_json: Path,
    classification_csv: Optional[Path] = None,
    limit: Optional[int] = None,
    engine: str = "auto",
    cr_session: Path = DEFAULT_CR_SESSION,
) -> dict[str, object]:
    """Extrait les mutants survivants et écrit survivants.json."""
    chosen = engine
    if chosen == "auto":
        chosen = "cosmic-ray" if sys.platform == "win32" else "mutmut"

    if chosen == "cosmic-ray":
        mutants, class_rows = _extract_from_cosmic_ray(cr_session, limit)
    else:
        mutants, class_rows = _extract_from_mutmut(limit)

    payload = {"mutants": mutants}
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    if classification_csv is not None:
        classification_csv.parent.mkdir(parents=True, exist_ok=True)
        with classification_csv.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=[
                    "mutant_id",
                    "module",
                    "function",
                    "line",
                    "mutation_type",
                    "categorie",
                    "exemple_commentaire",
                ],
            )
            writer.writeheader()
            writer.writerows(class_rows)

    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description="Extraire les mutants survivants dans results/survivants.json.")
    parser.add_argument("--out", default="results/survivants.json", help="Chemin du JSON de sortie.")
    parser.add_argument(
        "--classification-csv",
        default="results/classification_survivants.csv",
        help="Chemin du squelette CSV pour la taxonomie des survivants.",
    )
    parser.add_argument("--limit", type=int, default=50, help="Nombre max de survivants à extraire (défaut: 50).")
    parser.add_argument("--engine", choices=("auto", "mutmut", "cosmic-ray"), default="auto", help="Moteur de mutation.")
    parser.add_argument("--cr-session", default=str(DEFAULT_CR_SESSION), help="Fichier SQLite cosmic-ray.")
    args = parser.parse_args()

    payload = extract_survivors(
        out_json=Path(args.out),
        classification_csv=Path(args.classification_csv) if args.classification_csv else None,
        limit=args.limit,
        engine=args.engine,
        cr_session=Path(args.cr_session),
    )
    print(f"Survivants extraits : {len(payload['mutants'])} -> {args.out}")
    if args.classification_csv:
        print(f"Squelette de classification généré -> {args.classification_csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
