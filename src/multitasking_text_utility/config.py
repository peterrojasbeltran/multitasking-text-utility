from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    openai_api_key: str | None
    openai_model: str
    temperature: float
    max_output_tokens: int
    min_confidence_for_autoresolve: float


def load_settings(env_path: Path | None = None) -> Settings:
    env_path = env_path or (Path.cwd() / ".env")
    if env_path.exists():
        load_dotenv(env_path)

    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    temperature = float(os.getenv("OPENAI_TEMPERATURE", "0.2"))
    max_output_tokens = int(os.getenv("OPENAI_MAX_OUTPUT_TOKENS", "350"))
    min_conf = float(os.getenv("MIN_CONFIDENCE_FOR_AUTORESOLVE", "0.6"))

    # Permite modo local (sin clave) para pruebas/CI
    if api_key is not None and api_key.strip() == "":
        api_key = None

    return Settings(
        openai_api_key=api_key,
        openai_model=model,
        temperature=temperature,
        max_output_tokens=max_output_tokens,
        min_confidence_for_autoresolve=min_conf,
    )
