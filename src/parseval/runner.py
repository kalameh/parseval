"""Benchmark runner for parseval."""

from __future__ import annotations

import json
import time
from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .providers import LLMProvider
from .scorers import evaluate_task_response


@dataclass
class TaskEvalResult:
    task_id: str
    category: str
    score: float
    passed: bool
    latency_ms: int
    notes: list[str]
    response_preview: str


@dataclass
class EvalSummary:
    provider: str
    model: str
    dataset: str
    timestamp_utc: str
    overall_score: float
    pass_rate: float
    category_scores: dict[str, float]
    results: list[TaskEvalResult]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def load_dataset(path: Path, categories: set[str] | None = None, limit: int | None = None) -> list[dict[str, Any]]:
    tasks: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        item = json.loads(line)
        if categories and item.get("category") not in categories:
            continue
        tasks.append(item)
        if limit and len(tasks) >= limit:
            break
    return tasks


def run_benchmark(
    provider: LLMProvider,
    dataset_path: Path,
    categories: set[str] | None = None,
    limit: int | None = None,
) -> EvalSummary:
    tasks = load_dataset(dataset_path, categories=categories, limit=limit)
    results: list[TaskEvalResult] = []
    cat_buckets: dict[str, list[float]] = defaultdict(list)

    for task in tasks:
        t0 = time.perf_counter()
        response = provider.complete(task["prompt"])
        elapsed_ms = int((time.perf_counter() - t0) * 1000)

        scored = evaluate_task_response(task, response)
        cat_buckets[task["category"]].append(scored.score)
        results.append(
            TaskEvalResult(
                task_id=task["id"],
                category=task["category"],
                score=scored.score,
                passed=scored.passed,
                latency_ms=elapsed_ms,
                notes=scored.notes,
                response_preview=response[:240],
            )
        )

    overall = round(sum(r.score for r in results) / max(len(results), 1), 4)
    pass_rate = round(sum(1 for r in results if r.passed) / max(len(results), 1), 4)
    cat_scores = {k: round(sum(v) / len(v), 4) for k, v in sorted(cat_buckets.items())}

    return EvalSummary(
        provider=provider.name,
        model=provider.model,
        dataset=dataset_path.name,
        timestamp_utc=datetime.now(timezone.utc).isoformat(),
        overall_score=overall,
        pass_rate=pass_rate,
        category_scores=cat_scores,
        results=results,
    )
