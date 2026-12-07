# ParsEval

> فارسی: [README.fa.md](README.fa.md)

A native Persian LLM benchmark and evaluation harness, with support for OpenAI-compatible APIs and local Ollama models.

## Why another benchmark?

Instead of machine-translating English datasets, all 25 tasks of the first dataset version (`datasets/fa_native_v1.jsonl`) were authored natively in Persian across five real-world domains:

1. `tone_and_editing` — converting colloquial tone to formal, and copy-editing
2. `tech_translation` — translating and explaining technical concepts without a machine-translated feel
3. `persian_coding` — coding from Persian prompts, scored by actually running tests
4. `admin_summarization` — summarizing and extracting JSON from administrative and contractual texts
5. `cultural_reasoning` — proverbs, the Solar Hijri calendar, and Persian linguistic nuance

## Features

- Providers: any OpenAI-compatible API (`openai`), local `ollama`, and a `mock` provider for key-free smoke runs
- Dataset validation command, per-category filtering, and run limits for quick iterations
- Automatic leaderboard generation from a folder of result files
- No runtime dependencies beyond the Python standard library

## Requirements

- Python 3.9 or newer
- For real runs: an API key for an OpenAI-compatible service, or a local Ollama server

## Quick start

```bash
pip install -e .

# Validate the dataset
parseval validate-dataset

# Quick smoke run, no API key needed (mock provider)
parseval run --provider mock --model demo-v1 -o results/demo.json

# Evaluate a local model on Ollama
parseval run --provider ollama --model qwen2.5:7b -o results/qwen2.5-7b.json

# Evaluate OpenAI / OpenRouter / other compatible models
OPENAI_API_KEY=... parseval run --provider openai --model gpt-4o-mini -o results/gpt4o-mini.json

# Build a leaderboard from all result files
parseval leaderboard results/ -o LEADERBOARD.md
```

## ⚠️ Security warning

Tasks in the `persian_coding` category are scored by **actually executing the code the model generates** on your machine. Execution happens in a restricted in-process namespace (only safe builtins and an allow-list of standard modules such as `re` and `math`; no file, network, or process access) — but an in-process restriction is **not a complete sandbox**. If you evaluate an untrusted model or service, run the benchmark inside a container (Docker) or a virtual machine.

## Running the tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE). Copyright (c) Kalameh.
