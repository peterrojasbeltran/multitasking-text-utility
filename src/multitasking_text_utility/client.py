from __future__ import annotations

import json
import time
from dataclasses import dataclass
from typing import Any, Dict

from openai import OpenAI

from .metrics import TokenUsage, estimate_cost_usd
from .retry import retry_with_backoff


@dataclass(frozen=True)
class LLMResult:
    raw_json: Dict[str, Any]
    usage: TokenUsage
    latency_ms: int
    model: str
    estimated_cost_usd: float


def _safe_int(x: Any) -> int:
    try:
        return int(x)
    except Exception:
        return 0


def call_openai_json(
    *,
    api_key: str,
    model: str,
    messages: list[dict[str, Any]],
    temperature: float,
    max_output_tokens: int,
) -> LLMResult:
    client = OpenAI(api_key=api_key)

    def _do_call():
        t0 = time.perf_counter()
        resp = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_output_tokens,
            response_format={"type": "json_object"},
        )
        latency_ms = int((time.perf_counter() - t0) * 1000)

        content = resp.choices[0].message.content or "{}"
        raw_json = json.loads(content)

        u = getattr(resp, "usage", None)
        prompt_tokens = _safe_int(getattr(u, "prompt_tokens", 0))
        completion_tokens = _safe_int(getattr(u, "completion_tokens", 0))
        total_tokens = _safe_int(getattr(u, "total_tokens", prompt_tokens + completion_tokens))

        usage = TokenUsage(prompt_tokens, completion_tokens, total_tokens)
        cost = estimate_cost_usd(model, usage)

        return LLMResult(raw_json, usage, latency_ms, model, cost)

    return retry_with_backoff(_do_call)
