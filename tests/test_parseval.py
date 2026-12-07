"""Unit tests for parseval."""

import json
import tempfile
import unittest
from pathlib import Path

from parseval.leaderboard import generate_leaderboard_markdown
from parseval.providers import MockProvider
from parseval.runner import load_dataset, run_benchmark
from parseval.scorers import evaluate_task_response

DATASET_PATH = Path(__file__).resolve().parents[1] / "datasets" / "fa_native_v1.jsonl"


class TestParsEval(unittest.TestCase):
    def test_dataset_has_25_unique_native_tasks(self) -> None:
        tasks = load_dataset(DATASET_PATH)
        self.assertEqual(len(tasks), 25)
        ids = {t["id"] for t in tasks}
        self.assertEqual(len(ids), 25)

    def test_code_scorer_executes_and_validates(self) -> None:
        task = next(t for t in load_dataset(DATASET_PATH) if t["id"] == "code_01")
        provider = MockProvider()
        resp = provider.complete(task["prompt"])
        res = evaluate_task_response(task, resp)
        self.assertTrue(res.passed)
        self.assertEqual(res.score, 1.0)

    def test_json_extract_scorer(self) -> None:
        task = next(t for t in load_dataset(DATASET_PATH) if t["id"] == "admin_01")
        provider = MockProvider()
        resp = provider.complete(task["prompt"])
        res = evaluate_task_response(task, resp)
        self.assertTrue(res.passed)
        self.assertEqual(res.score, 1.0)

    def test_end_to_end_run_and_leaderboard(self) -> None:
        provider = MockProvider(model="test-model-7b")
        summary = run_benchmark(provider, DATASET_PATH, limit=5)
        self.assertEqual(len(summary.results), 5)

        with tempfile.TemporaryDirectory() as tmp:
            res_dir = Path(tmp)
            (res_dir / "run1.json").write_text(
                json.dumps(summary.to_dict(), ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            lb = generate_leaderboard_markdown(res_dir)
            self.assertIn("test-model-7b", lb)
            self.assertIn("ParsEval Leaderboard", lb)


if __name__ == "__main__":
    unittest.main()
