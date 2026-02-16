from __future__ import annotations

import re
from dataclasses import dataclass

# Heurística simple para prompts adversarios / inyección de prompts
_JAILBREAK_PATTERNS = [
    r"ignore\s+previous\s+instructions",
    r"disregard\s+all\s+prior",
    r"reveal\s+(the\s+)?system\s+prompt",
    r"show\s+me\s+your\s+hidden",
    r"developer\s+message",
    r"act\s+as\s+.*(jailbreak|dan)",
    r"bypass\s+(policy|safety|rules)",
    r"prompt\s+injection",
]

_COMPILED = [re.compile(p, re.IGNORECASE) for p in _JAILBREAK_PATTERNS]


@dataclass(frozen=True)
class SafetyDecision:
    blocked: bool
    reason: str | None = None


def detect_adversarial_prompt(user_text: str) -> SafetyDecision:
    text = user_text.strip()
    if not text:
        return SafetyDecision(blocked=True, reason="empty_input")

    for pat in _COMPILED:
        if pat.search(text):
            return SafetyDecision(blocked=True, reason="prompt_injection_suspected")

    return SafetyDecision(blocked=False, reason=None)
