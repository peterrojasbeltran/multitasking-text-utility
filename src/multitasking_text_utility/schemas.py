from __future__ import annotations

from typing import List, Literal, Optional
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal

PriorityLevel = Literal["Low", "Medium", "High", "Urgent"]

TaskType = Literal["summarize", "classify", "extract", "rewrite", "qa", "other"]


class Metrics(BaseModel):
    model_config = ConfigDict(extra="forbid")

    latency_ms: int = Field(ge=0)
    prompt_tokens: int = Field(ge=0)
    completion_tokens: int = Field(ge=0)
    total_tokens: int = Field(ge=0)
    estimated_cost_usd: float = Field(ge=0)
    model: str


class Safety(BaseModel):
    model_config = ConfigDict(extra="forbid")

    blocked: bool
    reason: Optional[str] = None


class AssistantResponse(BaseModel):
    """Stable JSON contract for downstream systems."""
    model_config = ConfigDict(extra="forbid")

    answer: str = Field(min_length=1)
    confidence: float = Field(ge=0, le=1)
    actions: List[str] = Field(default_factory=list)
    task_type: TaskType = "other"
    metrics: Metrics
    safety: Safety
    priority: PriorityLevel

