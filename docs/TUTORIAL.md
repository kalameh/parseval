# ParsEval Tutorial

> فارسی: [TUTORIAL.fa.md](TUTORIAL.fa.md)

From installation to a leaderboard, step by step.

## 1. Install

Python 3.9+ is all you need — ParsEval has no third-party dependencies:

```bash
git clone https://github.com/<your-username>/parseval.git
cd parseval
pip install -e .
```

## 2. Validate the dataset

```bash
parseval validate-dataset
```

This checks `datasets/fa_native_v1.jsonl` (25 tasks, 5 categories) for structural errors. Run it again whenever you edit or extend the dataset.

## 3. First run: the mock provider (no key needed)

```bash
parseval run --provider mock --model demo-v1 -o results/demo.json
```

The mock provider returns canned responses, so you can see the full pipeline — prompting, scoring, and the results file — without any API key. The result JSON contains an overall score, a pass rate, per-category scores, and a per-task breakdown.

Useful knobs while iterating:

```bash
# Only one category
parseval run --provider mock --model demo-v1 --categories persian_coding -o results/coding.json

# Only the first 5 tasks
parseval run --provider mock --model demo-v1 --limit 5 -o results/quick.json
```

## 4. Evaluate a local model with Ollama

Start Ollama with a model pulled, then:

```bash
parseval run --provider ollama --model qwen2.5:7b -o results/qwen2.5-7b.json
```

The Ollama provider talks to `http://localhost:11434` by default.

## 5. Evaluate an API model (OpenAI-compatible)

```bash
export OPENAI_API_KEY=...
parseval run --provider openai --model gpt-4o-mini -o results/gpt4o-mini.json
```

The `openai` provider works with any OpenAI-compatible endpoint (OpenAI, OpenRouter, Groq, Together, vLLM, …). For a non-OpenAI endpoint, pass its base URL:

```bash
parseval run --provider openai --model <model-id> --base-url https://openrouter.ai/api/v1 -o results/model.json
```

(The API key is still read from the `OPENAI_API_KEY` environment variable.)

## 6. Build the leaderboard

After a few runs, aggregate every JSON file in a results directory:

```bash
parseval leaderboard results/ -o LEADERBOARD.md
```

## 7. Read the scores

Each task is scored by a scorer matched to its category — exact/structured checks for extraction tasks, rubric-style checks for editing and translation, and **real test execution** for `persian_coding` tasks. The headline numbers are:

- **Overall score** — mean task score across the run
- **Pass rate** — share of tasks passing their threshold
- **Category scores** — the same, broken down by the five domains

## 8. Safety note (please read before real runs)

`persian_coding` tasks execute model-generated code on your machine inside a restricted namespace (safe builtins only, an allow-list of standard modules, no file/network/process access). That restriction is in-process and is **not** a full sandbox. Evaluate untrusted models inside Docker or a VM.

## 9. Common problems

- **`OPENAI_API_KEY` errors / HTTP 401** — the variable is not exported in this shell, or the key does not belong to the endpoint in `--base-url`. Each provider account needs its own key.
- **Connection errors with Ollama** — the Ollama server is not running, or the model is not pulled (`ollama pull qwen2.5:7b`).
- **A run is slow** — 25 tasks means 25 model calls at temperature 0; use `--limit` and `--categories` for quick checks before a full run.
- **`validate-dataset` fails after your edit** — a JSONL line is malformed or a required field is missing; the error names the offending line.
