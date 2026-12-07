"""LLM provider adapters (OpenAI-compatible, Ollama, and Mock for offline tests)."""

from __future__ import annotations

import json
import os
import urllib.request
from typing import Protocol


class LLMProvider(Protocol):
    name: str
    model: str

    def complete(self, prompt: str) -> str:
        ...


class OpenAICompatibleProvider:
    """Works with OpenAI, OpenRouter, Groq, Together, vLLM, or any OpenAI-compatible endpoint."""

    def __init__(
        self,
        model: str,
        api_key: str | None = None,
        base_url: str = "https://api.openai.com/v1",
        temperature: float = 0.0,
    ) -> None:
        self.name = "openai-compatible"
        self.model = model
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self.base_url = base_url.rstrip("/")
        self.temperature = temperature

    def complete(self, prompt: str) -> str:
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": self.temperature,
        }
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=90) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()


class OllamaProvider:
    """Local Ollama chat endpoint adapter."""

    def __init__(self, model: str, base_url: str = "http://localhost:11434", temperature: float = 0.0) -> None:
        self.name = "ollama"
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.temperature = temperature

    def complete(self, prompt: str) -> str:
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"temperature": self.temperature},
        }
        req = urllib.request.Request(
            f"{self.base_url}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["message"]["content"].strip()


class MockProvider:
    """Deterministic mock provider for CI and local verification without API keys."""

    def __init__(self, model: str = "mock-fa-v1", responses: dict[str, str] | None = None) -> None:
        self.name = "mock"
        self.model = model
        self.responses = responses or {}

    def complete(self, prompt: str) -> str:
        for key, value in self.responses.items():
            if key in prompt:
                return value
        if "is_valid_iran_national_id" in prompt:
            return (
                "```python\n"
                "def is_valid_iran_national_id(code: str) -> bool:\n"
                "    if not code.isdigit() or len(code) != 10 or len(set(code)) == 1:\n"
                "        return False\n"
                "    check = int(code[9])\n"
                "    s = sum(int(code[i]) * (10 - i) for i in range(9)) % 11\n"
                "    return (s < 2 and check == s) or (s >= 2 and check == 11 - s)\n"
                "```"
            )
        if "JSON" in prompt and "amount" in prompt:
            return '{"amount": "پانصد میلیون ریال", "duration": "۴۵ روز کاری", "penalty": "نیم درصد روزانه"}'
        return "با احترام، پاسخ آزمایشی استاندارد و فارسی برای بررسی ارزیابی ارسال شد."
