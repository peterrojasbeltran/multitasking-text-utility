from __future__ import annotations

from dataclasses import dataclass

# Precios en USD por 1M de tokens (prompt / completion).
MODEL_PRICING = {
    "gpt-4o": {"prompt": 2.50, "completion": 10.00},
    "gpt-4o-mini": {"prompt": 0.150, "completion": 0.600},
    "gpt-4": {"prompt": 30.00, "completion": 60.00},
    "gpt-3.5-turbo": {"prompt": 0.50, "completion": 1.50},
}


@dataclass(frozen=True)
class TokenUsage:
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


def estimate_cost_usd(model: str, usage: TokenUsage) -> float:
    pricing = MODEL_PRICING.get(model)
    if not pricing:
        return 0.0

    prompt_cost = (usage.prompt_tokens / 1_000_000) * pricing["prompt"]
    completion_cost = (usage.completion_tokens / 1_000_000) * pricing["completion"]
    return round(prompt_cost + completion_cost, 8)
