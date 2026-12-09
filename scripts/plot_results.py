"""Génération des 3 graphiques d'analyse et synthèse des coûts (Semaine 4 - Membre B).

Graphiques produits dans results/figures/ :
1. avant_apres_par_module.png : comparaison mutation score (et couverture) avant / après par module.
2. score_par_iteration.png : évolution du mutation score et de la couverture par itération.
3. couverture_vs_mutation.png : nuage de points couverture vs mutation score par module.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def _to_float(val: Any, default: float = 0.0) -> float:
    try:
        return float(val)
    except (TypeError, ValueError):
        return default


def load_measure_csv(path: Path) -> list[dict[str, Any]]:
    """Charge un fichier CSV produit par scripts/measure.py."""
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def plot_avant_apres_par_module(
    avant_rows: list[dict[str, Any]],
    apres_rows: list[dict[str, Any]],
    out_path: Path,
) -> None:
    """Graphique 1 : Mutation score avant / après par module."""
    avant_map = {r["module"]: _to_float(r.get("mutation_score_pct")) for r in avant_rows if r["module"] != "TOTAL"}
    apres_map = {r["module"]: _to_float(r.get("mutation_score_pct")) for r in apres_rows if r["module"] != "TOTAL"}

    modules = sorted(set(avant_map) | set(apres_map))
    if not modules:
        return

    y_avant = [avant_map.get(m, 0.0) for m in modules]
    y_apres = [apres_map.get(m, 0.0) for m in modules]

    x = list(range(len(modules)))
    width = 0.36

    fig, ax = plt.subplots(figsize=(9, 5))
    bars1 = ax.bar([i - width / 2 for i in x], y_avant, width, label="Avant (v0)", color="#6c757d")
    bars2 = ax.bar([i + width / 2 for i in x], y_apres, width, label="Après renforcement", color="#1f77b4")

    ax.set_ylabel("Mutation Score (%)")
    ax.set_title("Mutation Score Avant / Après par module")
    ax.set_xticks(x)
    ax.set_xticklabels([Path(m).name for m in modules], rotation=15, ha="right")
    ax.set_ylim(0, 108)
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    for bar in list(bars1) + list(bars2):
        h = bar.get_height()
        ax.annotate(f"{h:.1f}%", xy=(bar.get_x() + bar.get_width() / 2, h), xytext=(0, 3),
                    textcoords="offset points", ha="center", va="bottom", fontsize=8)

    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_score_par_iteration(
    iterations_data: list[tuple[str, list[dict[str, Any]]]],
    out_path: Path,
) -> None:
    """Graphique 2 : Évolution du mutation score et de la couverture par itération."""
    labels: list[str] = []
    mut_scores: list[float] = []
    line_covs: list[float] = []
    branch_covs: list[float] = []

    for label, rows in iterations_data:
        total_row = next((r for r in rows if r["module"] == "TOTAL"), None)
        if not total_row:
            continue
        labels.append(label)
        mut_scores.append(_to_float(total_row.get("mutation_score_pct")))
        line_covs.append(_to_float(total_row.get("line_cov_pct")))
        branch_covs.append(_to_float(total_row.get("branch_cov_pct")))

    if not labels:
        return

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(labels, mut_scores, marker="o", linewidth=2.2, label="Mutation Score (%)", color="#d62728")
    ax.plot(labels, line_covs, marker="s", linewidth=1.8, linestyle="--", label="Couverture lignes (%)", color="#2ca02c")
    ax.plot(labels, branch_covs, marker="^", linewidth=1.8, linestyle=":", label="Couverture branches (%)", color="#1f77b4")

    for i, val in enumerate(mut_scores):
        ax.annotate(f"{val:.1f}%", xy=(i, val), xytext=(0, 6), textcoords="offset points", ha="center", fontsize=8)

    ax.set_ylabel("Pourcentage (%)")
    ax.set_title("Évolution des scores par itération")
    ax.set_ylim(0, 108)
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.4)

    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_couverture_vs_mutation(
    iterations_data: list[tuple[str, list[dict[str, Any]]]],
    out_path: Path,
) -> None:
    """Graphique 3 : Couverture lignes vs Mutation Score par module."""
    fig, ax = plt.subplots(figsize=(7.5, 6))
    colors = ["#6c757d", "#1f77b4", "#2ca02c", "#ff7f0e"]

    plotted = False
    for idx, (label, rows) in enumerate(iterations_data):
        mods = [r for r in rows if r["module"] != "TOTAL"]
        if not mods:
            continue
        xs = [_to_float(r.get("line_cov_pct")) for r in mods]
        ys = [_to_float(r.get("mutation_score_pct")) for r in mods]
        color = colors[idx % len(colors)]
        ax.scatter(xs, ys, label=label, color=color, s=75, alpha=0.85)
        for r, x_val, y_val in zip(mods, xs, ys):
            ax.annotate(Path(r["module"]).stem, (x_val, y_val), xytext=(5, 4),
                        textcoords="offset points", fontsize=8)
        plotted = True

    if not plotted:
        plt.close(fig)
        return

    ax.plot([0, 100], [0, 100], linestyle="--", color="#aaaaaa", linewidth=1, label="y = x (référence)")
    ax.set_xlabel("Couverture de lignes (%)")
    ax.set_ylabel("Mutation Score (%)")
    ax.set_title("Couverture de lignes vs Mutation Score")
    ax.set_xlim(0, 105)
    ax.set_ylim(0, 105)
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.4)

    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def summarize_costs(stats_csv: Path) -> None:
    """Affiche un résumé des coûts LLM (tokens & latence) depuis prompts/raw/generation_stats.csv."""
    if not stats_csv.exists():
        print("Coûts LLM : prompts/raw/generation_stats.csv non trouvé.")
        return
    total_tokens = 0
    total_latency = 0.0
    runs = 0
    with stats_csv.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            runs += 1
            total_tokens += int(_to_float(row.get("total_tokens", row.get("tokens", 0))))
            total_latency += _to_float(row.get("latency_s", row.get("duration_s", 0)))
    print(f"Coûts LLM ({runs} appels) : {total_tokens} tokens, {total_latency:.2f}s cumulés.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Générer les 3 graphiques dans results/figures/.")
    parser.add_argument("--avant", default="results/avant.csv", help="CSV avant renforcement.")
    parser.add_argument("--iter1", default="results/iter1.csv", help="CSV après itération 1.")
    parser.add_argument("--iter2", default="results/iter2.csv", help="CSV après itération 2 (optionnel).")
    parser.add_argument("--out-dir", default="results/figures", help="Dossier de sortie des graphiques.")
    parser.add_argument("--stats-csv", default="prompts/raw/generation_stats.csv", help="CSV des coûts LLM.")
    args = parser.parse_args()

    avant_rows = load_measure_csv(Path(args.avant))
    iter1_rows = load_measure_csv(Path(args.iter1))
    iter2_rows = load_measure_csv(Path(args.iter2))

    iterations: list[tuple[str, list[dict[str, Any]]]] = []
    if avant_rows:
        iterations.append(("Avant (v0)", avant_rows))
    if iter1_rows:
        iterations.append(("Itération 1", iter1_rows))
    if iter2_rows:
        iterations.append(("Itération 2", iter2_rows))

    if not iterations:
        print("Aucun fichier CSV de mesure trouvé (avant.csv / iter1.csv).", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir)
    apres_rows = iter2_rows or iter1_rows or avant_rows
    plot_avant_apres_par_module(avant_rows or apres_rows, apres_rows, out_dir / "avant_apres_par_module.png")
    plot_score_par_iteration(iterations, out_dir / "score_par_iteration.png")
    plot_couverture_vs_mutation(iterations, out_dir / "couverture_vs_mutation.png")

    summarize_costs(Path(args.stats_csv))
    print(f"Graphiques générés dans {out_dir}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
