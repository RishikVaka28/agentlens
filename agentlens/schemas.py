from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class SpanCreate(BaseModel):
    parent_span_id: str | None = None
    name: str = Field(min_length=1, max_length=200)
    span_type: str = Field(default="llm", max_length=80)
    model: str | None = None
    provider: str | None = None
    input: str | None = None
    output: str | None = None
    status: str = "ok"
    error: str | None = None
    latency_ms: int | None = Field(default=None, ge=0)
    prompt_tokens: int = Field(default=0, ge=0)
    completion_tokens: int = Field(default=0, ge=0)
    cost_usd: float = Field(default=0.0, ge=0)
    metadata: dict[str, Any] | None = None
    started_at: datetime | None = None
    ended_at: datetime | None = None


class TraceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    environment: str = "development"
    user_id: str | None = None
    session_id: str | None = None
    status: str = "ok"
    latency_ms: int | None = Field(default=None, ge=0)
    metadata: dict[str, Any] | None = None
    started_at: datetime | None = None
    ended_at: datetime | None = None
    spans: list[SpanCreate] = Field(default_factory=list)


class SpanRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    trace_id: str
    parent_span_id: str | None
    name: str
    span_type: str
    model: str | None
    provider: str | None
    input: str | None
    output: str | None
    status: str
    error: str | None
    latency_ms: int | None
    prompt_tokens: int
    completion_tokens: int
    cost_usd: float
    span_metadata: Any | None
    started_at: datetime | None
    ended_at: datetime | None
    created_at: datetime


class TraceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    environment: str
    user_id: str | None
    session_id: str | None
    status: str
    latency_ms: int | None
    total_prompt_tokens: int
    total_completion_tokens: int
    total_cost_usd: float
    trace_metadata: Any | None
    started_at: datetime | None
    ended_at: datetime | None
    created_at: datetime
    spans: list[SpanRead] = Field(default_factory=list)


class TraceSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    environment: str
    status: str
    latency_ms: int | None
    total_prompt_tokens: int
    total_completion_tokens: int
    total_cost_usd: float
    created_at: datetime


class HealthRead(BaseModel):
    status: str
    environment: str


class StatsSummary(BaseModel):
    trace_count: int
    span_count: int
    error_count: int
    total_prompt_tokens: int
    total_completion_tokens: int
    total_cost_usd: float
    average_latency_ms: float | None
