"""Markdown leaderboard generator from saved parseval JSON runs."""

from __future__ import annotations

import json
from pathlib import Path


def generate_leaderboard_markdown(results_dir: Path) -> str:
    runs = []
    for p in sorted(results_dir.glob("*.json")):
        runs.append(json.loads(p.read_text(encoding="utf-8")))

    runs.sort(key=lambda r: r.get("overall_score", 0.0), reverse=True)
    categories = sorted({c for r in runs for c in r.get("category_scores", {}).keys()})

    headers = ["Rank", "Model", "Provider", "Overall", "Pass Rate", *categories]
    lines = [
        "# ParsEval Leaderboard (Persian LLM Benchmark)",
        "",
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for rank, r in enumerate(runs, start=1):
        row = [
            str(rank),
            r.get("model", "-"),
            r.get("provider", "-"),
            f"{r.get('overall_score', 0) * 100:.1f}%",
            f"{r.get('pass_rate', 0) * 100:.1f}%",
        ]
        cat_map = r.get("category_scores", {})
        for c in categories:
            val = cat_map.get(c)
            row.append(f"{val * 100:.1f}%" if val is not None else "-")
        lines.append("| " + " | ".join(row) + " |")

    return "\n".join(lines) + "\n"
