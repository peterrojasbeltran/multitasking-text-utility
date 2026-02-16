from __future__ import annotations

import argparse
import json
from typing import Any, Dict

import csv
from datetime import datetime
from pathlib import Path


from .config import load_settings
from .logger import setup_logging
from .prompts import build_messages
from .safety import detect_adversarial_prompt
from .client import call_openai_json
from .schemas import AssistantResponse, Metrics, Safety


def _local_fallback(_: str) -> Dict[str, Any]:
    return {
        "answer": "No LLM configured (missing OPENAI_API_KEY). Please set it in your environment to get an AI response.",
        "confidence": 0.0,
        "actions": ["set_openai_api_key", "retry_request"],
        "task_type": "other",
        "priority": "Low",
    }


def build_response(question: str) -> AssistantResponse:
    settings = load_settings()

    decision = detect_adversarial_prompt(question)
    if decision.blocked:
        return AssistantResponse(
            answer="I can’t help with that request. Please ask a normal customer support question.",
            confidence=0.0,
            actions=["escalate_to_human"],
            task_type="other",
            priority="Low",
            metrics=Metrics(
                latency_ms=0,
                prompt_tokens=0,
                completion_tokens=0,
                total_tokens=0,
                estimated_cost_usd=0.0,
                model=settings.openai_model,
            ),
            safety=Safety(blocked=True, reason=decision.reason),
        )

    if not settings.openai_api_key:
        raw = _local_fallback(question)
        return AssistantResponse(
            **raw,
            metrics=Metrics(
                latency_ms=0,
                prompt_tokens=0,
                completion_tokens=0,
                total_tokens=0,
                estimated_cost_usd=0.0,
                model=settings.openai_model,
            ),
            safety=Safety(blocked=False, reason=None),
        )

    messages = build_messages(question)
    result = call_openai_json(
        api_key=settings.openai_api_key,
        model=settings.openai_model,
        messages=messages,
        temperature=settings.temperature,
        max_output_tokens=settings.max_output_tokens,
    )

    base = result.raw_json
    actions = list(base.get("actions") or [])
    confidence = float(base.get("confidence", 0.0))

    if confidence < settings.min_confidence_for_autoresolve and "escalate_to_human" not in actions:
        actions.append("escalate_to_human")

    return AssistantResponse(
        answer=str(base.get("answer", "")).strip() or "I need more information to help.",
        confidence=max(0.0, min(1.0, confidence)),
        actions=[str(a) for a in actions],
        task_type=base.get("task_type", "other"),
        priority=str(base.get("priority", "Low")),
        metrics=Metrics(
            latency_ms=result.latency_ms,
            prompt_tokens=result.usage.prompt_tokens,
            completion_tokens=result.usage.completion_tokens,
            total_tokens=result.usage.total_tokens,
            estimated_cost_usd=result.estimated_cost_usd,
            model=result.model,
        ),
        safety=Safety(blocked=False, reason=None),
    )


def main(argv: list[str] | None = None) -> int:
    setup_logging()

    parser = argparse.ArgumentParser(description="Multitasking Text Utility (Module 1)")
    parser.add_argument("--question", "-q", required=True, help="User question / text input")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    args = parser.parse_args(argv)

    out = build_response(args.question)
    
    save_metrics(args.question, out)

    payload = out.model_dump()

    print(json.dumps(payload, ensure_ascii=False, indent=2 if args.pretty else None))
    return 0

def save_metrics(question: str, response: AssistantResponse):
    metrics_dir = Path("metrics")
    metrics_dir.mkdir(exist_ok=True)

    file_path = metrics_dir / "metrics.csv"
    file_exists = file_path.exists()

    with open(file_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        # Escribir header solo si no existe
        if not file_exists:
            writer.writerow([
                "timestamp",
                "question",
                "priority",
                "confidence",
                "latency_ms",
                "prompt_tokens",
                "completion_tokens",
                "total_tokens",
                "estimated_cost_usd",
                "model",
                "blocked"
            ])

        writer.writerow([
            datetime.utcnow().isoformat(),
            question,
            response.priority,
            response.confidence,
            response.metrics.latency_ms,
            response.metrics.prompt_tokens,
            response.metrics.completion_tokens,
            response.metrics.total_tokens,
            response.metrics.estimated_cost_usd,
            response.metrics.model,
            response.safety.blocked
        ])
