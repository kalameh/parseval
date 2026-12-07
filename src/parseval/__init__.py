"""parseval: Native Persian LLM benchmark dataset and evaluation harness."""

from .leaderboard import generate_leaderboard_markdown
from .providers import MockProvider, OllamaProvider, OpenAICompatibleProvider
from .runner import EvalSummary, load_dataset, run_benchmark

__all__ = [
    "EvalSummary",
    "MockProvider",
    "OllamaProvider",
    "OpenAICompatibleProvider",
    "generate_leaderboard_markdown",
    "load_dataset",
    "run_benchmark",
]
__version__ = "0.1.0"
