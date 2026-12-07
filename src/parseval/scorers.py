"""Deterministic and JSON/Code scorers for Persian LLM evaluation.

Security note: the ``python_code`` scorer executes model-generated code.
It runs inside a restricted namespace (curated builtins, allow-listed
imports only, no file/network/process access), but in-process restriction
is not a perfect sandbox — evaluate untrusted models or endpoints inside
a container or VM.
"""

from __future__ import annotations

import builtins as _builtins_module
import json
import re
from dataclasses import dataclass
from typing import Any

CODE_BLOCK_RE = re.compile(r"```(?:python)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)
JSON_BLOCK_RE = re.compile(r"\{.*\}", re.DOTALL)
ARABIC_BAD_CHARS_RE = re.compile(r"[\u064a\u0643]")


@dataclass
class ScoreResult:
    score: float  # 0.0 to 1.0
    passed: bool
    notes: list[str]


def score_constraint(response: str, criteria: dict[str, Any]) -> ScoreResult:
    notes: list[str] = []
    checks = 0
    passed_checks = 0

    for kw in criteria.get("required_all", []):
        checks += 1
        if kw in response:
            passed_checks += 1
        else:
            notes.append(f"عبارت الزامی یافت نشد: {kw}")

    req_any = criteria.get("required_any", [])
    if req_any:
        checks += 1
        if any(kw in response for kw in req_any):
            passed_checks += 1
        else:
            notes.append(f"هیچ‌یک از عبارات کلیدی یافت نشد: {', '.join(req_any)}")

    for bad in criteria.get("forbidden", []):
        checks += 1
        if bad not in response:
            passed_checks += 1
        else:
            notes.append(f"عبارت غیرمجاز در پاسخ وجود دارد: {bad}")

    if "min_chars" in criteria:
        checks += 1
        if len(response.strip()) >= criteria["min_chars"]:
            passed_checks += 1
        else:
            notes.append("طول پاسخ کمتر از حداقل مجاز است")

    if "max_chars" in criteria:
        checks += 1
        if len(response.strip()) <= criteria["max_chars"]:
            passed_checks += 1
        else:
            notes.append("طول پاسخ بیشتر از حداکثر مجاز است")

    if criteria.get("check_persian_orthography"):
        checks += 1
        if not ARABIC_BAD_CHARS_RE.search(response):
            passed_checks += 1
        else:
            notes.append("استفاده از حروف عربی ي/ك به جای ی/ک فارسی")

    score = round(passed_checks / max(checks, 1), 3)
    return ScoreResult(score=score, passed=score >= 0.8, notes=notes)


def score_json_extract(response: str, criteria: dict[str, Any]) -> ScoreResult:
    match = JSON_BLOCK_RE.search(response)
    if not match:
        return ScoreResult(score=0.0, passed=False, notes=["خروجی JSON معتبر یافت نشد"])
    try:
        parsed = json.loads(match.group(0))
    except json.JSONDecodeError as exc:
        return ScoreResult(score=0.0, passed=False, notes=[f"خطای پارس JSON: {exc}"])

    req_keys = criteria.get("required_keys", [])
    missing = [k for k in req_keys if k not in parsed]
    if missing:
        score = round((len(req_keys) - len(missing)) / max(len(req_keys), 1), 3)
        return ScoreResult(score=score, passed=False, notes=[f"کلیدهای مفقود: {', '.join(missing)}"])
    return ScoreResult(score=1.0, passed=True, notes=[])


# --- Restricted execution environment for model-generated code -----------
# Model output is untrusted: it is executed with a curated set of builtins
# and an import allow-list, so it cannot touch the filesystem, network,
# processes, or the interpreter internals. This raises the bar substantially
# but is NOT a complete sandbox; see the module docstring.

_SAFE_MODULES = frozenset(
    {
        "re",
        "math",
        "json",
        "string",
        "collections",
        "itertools",
        "functools",
        "unicodedata",
        "decimal",
        "fractions",
        "random",
        "datetime",
    }
)

_SAFE_BUILTIN_NAMES = (
    "abs", "all", "any", "ascii", "bin", "bool", "bytearray", "bytes",
    "callable", "chr", "complex", "dict", "divmod", "enumerate", "filter",
    "float", "format", "frozenset", "hash", "hex", "int", "isinstance",
    "issubclass", "iter", "len", "list", "map", "max", "min", "next",
    "object", "oct", "ord", "pow", "print", "range", "repr", "reversed",
    "round", "set", "slice", "sorted", "str", "sum", "tuple", "type", "zip",
    "ArithmeticError", "AssertionError", "AttributeError", "Exception",
    "IndexError", "KeyError", "LookupError", "NameError", "RuntimeError",
    "StopIteration", "TypeError", "ValueError", "ZeroDivisionError",
)

_real_import = _builtins_module.__import__


def _guarded_import(name, globals=None, locals=None, fromlist=(), level=0):  # noqa: A002 - mirrors __import__ signature
    root = name.split(".")[0]
    if root not in _SAFE_MODULES:
        raise ImportError(f"import of '{name}' is not allowed in the parseval scoring sandbox")
    return _real_import(name, globals, locals, fromlist, level)


def _sandbox_builtins() -> dict[str, Any]:
    safe = {
        n: getattr(_builtins_module, n)
        for n in _SAFE_BUILTIN_NAMES
        if hasattr(_builtins_module, n)
    }
    safe["__import__"] = _guarded_import
    safe["__build_class__"] = _builtins_module.__build_class__
    return safe


def score_python_code(response: str, criteria: dict[str, Any]) -> ScoreResult:
    match = CODE_BLOCK_RE.search(response)
    code = match.group(1) if match else response
    namespace: dict[str, Any] = {"__builtins__": _sandbox_builtins()}
    try:
        exec(code, namespace)  # noqa: S102 - restricted namespace, see note above
    except Exception as exc:  # noqa: BLE001
        return ScoreResult(score=0.0, passed=False, notes=[f"خطای اجرای کد: {exc}"])

    fn_name = criteria.get("function_name")
    if fn_name and fn_name not in namespace:
        return ScoreResult(score=0.0, passed=False, notes=[f"تابع `{fn_name}` تعریف نشده است"])

    tests = criteria.get("tests", [])
    passed_tests = 0
    notes: list[str] = []
    for t in tests:
        try:
            exec(t, namespace)  # noqa: S102 - same restricted namespace
            passed_tests += 1
        except Exception as exc:  # noqa: BLE001
            notes.append(f"تست ناموفق ({t}): {exc}")

    score = round(passed_tests / max(len(tests), 1), 3)
    return ScoreResult(score=score, passed=score == 1.0, notes=notes)


def evaluate_task_response(task: dict[str, Any], response: str) -> ScoreResult:
    scorer = task.get("scorer", "constraint")
    criteria = task.get("criteria", {})
    if scorer == "python_code":
        return score_python_code(response, criteria)
    if scorer == "json_extract":
        return score_json_extract(response, criteria)
    return score_constraint(response, criteria)
