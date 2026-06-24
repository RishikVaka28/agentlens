from __future__ import annotations

from dataclasses import dataclass, field
from time import perf_counter
from typing import Any

import httpx


@dataclass
class Span:
    name: str
    span_type: str = "llm"
    model: str | None = None
    provider: str | None = None
    input: str | None = None
    output: str | None = None
    status: str = "ok"
    error: str | None = None
    latency_ms: int | None = None
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cost_usd: float = 0.0
    metadata: dict[str, Any] | None = None


@dataclass
class TraceBuilder:
    name: str
    environment: str = "development"
    user_id: str | None = None
    session_id: str | None = None
    metadata: dict[str, Any] | None = None
    spans: list[Span] = field(default_factory=list)

    def add_span(self, **kwargs: Any) -> Span:
        span = Span(**kwargs)
        self.spans.append(span)
        return span

    def to_payload(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "environment": self.environment,
            "user_id": self.user_id,
            "session_id": self.session_id,
            "metadata": self.metadata,
            "spans": [span.__dict__ for span in self.spans],
        }


class AgentLensClient:
    def __init__(self, base_url: str = "http://localhost:8000", timeout: float = 10.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def create_trace(
        self,
        name: str,
        environment: str = "development",
        user_id: str | None = None,
        session_id: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> TraceBuilder:
        return TraceBuilder(
            name=name,
            environment=environment,
            user_id=user_id,
            session_id=session_id,
            metadata=metadata,
        )

    def submit_trace(self, trace: TraceBuilder) -> dict[str, Any]:
        response = httpx.post(
            f"{self.base_url}/v1/traces",
            json=trace.to_payload(),
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def timed_span(self, trace: TraceBuilder, **kwargs: Any) -> "_TimedSpan":
        return _TimedSpan(trace, kwargs)


class _TimedSpan:
    def __init__(self, trace: TraceBuilder, span_kwargs: dict[str, Any]) -> None:
        self.trace = trace
        self.span_kwargs = span_kwargs
        self.started_at = 0.0

    def __enter__(self) -> "_TimedSpan":
        self.started_at = perf_counter()
        return self

    def __exit__(self, exc_type: object, exc: BaseException | None, traceback: object) -> None:
        latency_ms = int((perf_counter() - self.started_at) * 1000)
        if exc is not None:
            self.span_kwargs["status"] = "error"
            self.span_kwargs["error"] = str(exc)
        self.span_kwargs["latency_ms"] = latency_ms
        self.trace.add_span(**self.span_kwargs)
