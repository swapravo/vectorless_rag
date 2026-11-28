"""Ollama JSON client with disk caching and per-ranker statistics."""

import hashlib
import json
import os
import re
import time
from pathlib import Path

import requests


OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:4b")
CACHE_DIR = Path(__file__).resolve().parent / "cache" / "llm"

CURRENT_RANKER = "unknown"
STATS = {}


def _stats_for_current():
    return STATS.setdefault(
        CURRENT_RANKER,
        {"calls": 0, "index_calls": 0, "cache_hits": 0, "json_failures": 0, "seconds": 0.0},
    )


def chat_json(prompt: str, schema: dict, tag: str = "query") -> dict:
    """Call Ollama for constrained JSON, caching successful responses by input."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(
        (OLLAMA_MODEL + json.dumps(schema, sort_keys=True) + prompt).encode("utf-8")
    ).hexdigest()
    cache_path = CACHE_DIR / f"{key}.json"

    stats = _stats_for_current()
    if cache_path.exists():
        stats["cache_hits"] += 1
        try:
            return json.loads(cache_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            cache_path.unlink(missing_ok=True)

    stats["calls"] += 1
    if tag == "index":
        stats["index_calls"] += 1

    payload = {
        "model": OLLAMA_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "think": False,
        "format": schema,
        "options": {"temperature": 0, "seed": 42},
    }

    started = time.perf_counter()
    parsed = {}
    for _ in range(3):
        try:
            response = requests.post(
                f"{OLLAMA_URL.rstrip('/')}/api/chat",
                json=payload,
                timeout=180,
            )
            response.raise_for_status()
            content = response.json()["message"]["content"]
            content = re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL).strip()
            parsed = json.loads(content)
            break
        except (requests.RequestException, KeyError, json.JSONDecodeError):
            parsed = {}

    stats["seconds"] += time.perf_counter() - started

    if not parsed:
        stats["json_failures"] += 1
        return {}

    cache_path.write_text(json.dumps(parsed, ensure_ascii=False), encoding="utf-8")
    return parsed


if __name__ == "__main__":
    started = time.perf_counter()
    result = chat_json(
        "Return a JSON object with exactly one field named ok.",
        {"type": "object", "properties": {"ok": {"type": "boolean"}}, "required": ["ok"]},
        tag="test",
    )
    print(f"seconds={time.perf_counter() - started:.3f} result={result}")
