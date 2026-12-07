"""CLI for parseval."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .leaderboard import generate_leaderboard_markdown
from .providers import MockProvider, OllamaProvider, OpenAICompatibleProvider
from .runner import load_dataset, run_benchmark


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="parseval", description="Native Persian LLM Benchmark Harness")
    sub = parser.add_subparsers(dest="command", required=True)

    run_p = sub.add_parser("run", help="Run benchmark against a model")
    run_p.add_argument("--provider", choices=("openai", "ollama", "mock"), required=True)
    run_p.add_argument("--model", required=True)
    run_p.add_argument("--base-url", default=None)
    run_p.add_argument("--dataset", type=Path, default=Path("datasets/fa_native_v1.jsonl"))
    run_p.add_argument("--categories", nargs="*", default=None)
    run_p.add_argument("--limit", type=int, default=None)
    run_p.add_argument("-o", "--output", type=Path, default=None)

    lb_p = sub.add_parser("leaderboard", help="Generate Markdown leaderboard from JSON results")
    lb_p.add_argument("results_dir", type=Path)
    lb_p.add_argument("-o", "--output", type=Path, default=Path("LEADERBOARD.md"))

    val_p = sub.add_parser("validate-dataset", help="Validate JSONL dataset integrity")
    val_p.add_argument("dataset", type=Path, default=Path("datasets/fa_native_v1.jsonl"), nargs="?")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "validate-dataset":
        tasks = load_dataset(args.dataset)
        ids = [t["id"] for t in tasks]
        assert len(ids) == len(set(ids)), "Duplicate task IDs detected!"
        print(f"OK: {len(tasks)} valid Persian tasks loaded from {args.dataset}.")
        return 0

    if args.command == "leaderboard":
        md = generate_leaderboard_markdown(args.results_dir)
        args.output.write_text(md, encoding="utf-8")
        print(f"Leaderboard written to {args.output}")
        return 0

    if args.provider == "openai":
        provider = OpenAICompatibleProvider(
            model=args.model,
            base_url=args.base_url or "https://api.openai.com/v1",
        )
    elif args.provider == "ollama":
        provider = OllamaProvider(
            model=args.model,
            base_url=args.base_url or "http://localhost:11434",
        )
    else:
        provider = MockProvider(model=args.model)

    cat_set = set(args.categories) if args.categories else None
    summary = run_benchmark(provider, args.dataset, categories=cat_set, limit=args.limit)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(summary.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Saved run to {args.output}")

    print(f"Model: {summary.model} | Overall: {summary.overall_score * 100:.1f}% | Pass Rate: {summary.pass_rate * 100:.1f}%")
    return 0


if __name__ == "__main__":
    sys.exit(main())
