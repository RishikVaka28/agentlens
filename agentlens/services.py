from sqlalchemy import Select, desc, func, select
from sqlalchemy.orm import Session, selectinload

from agentlens.models import TraceRun, TraceSpan
from agentlens.schemas import TraceCreate


def create_trace(session: Session, payload: TraceCreate) -> TraceRun:
    total_prompt_tokens = sum(span.prompt_tokens for span in payload.spans)
    total_completion_tokens = sum(span.completion_tokens for span in payload.spans)
    total_cost_usd = sum(span.cost_usd for span in payload.spans)

    trace = TraceRun(
        name=payload.name,
        environment=payload.environment,
        user_id=payload.user_id,
        session_id=payload.session_id,
        status=payload.status,
        latency_ms=payload.latency_ms,
        total_prompt_tokens=total_prompt_tokens,
        total_completion_tokens=total_completion_tokens,
        total_cost_usd=round(total_cost_usd, 8),
        trace_metadata=payload.metadata,
        started_at=payload.started_at,
        ended_at=payload.ended_at,
    )

    for span_payload in payload.spans:
        trace.spans.append(
            TraceSpan(
                parent_span_id=span_payload.parent_span_id,
                name=span_payload.name,
                span_type=span_payload.span_type,
                model=span_payload.model,
                provider=span_payload.provider,
                input=span_payload.input,
                output=span_payload.output,
                status=span_payload.status,
                error=span_payload.error,
                latency_ms=span_payload.latency_ms,
                prompt_tokens=span_payload.prompt_tokens,
                completion_tokens=span_payload.completion_tokens,
                cost_usd=span_payload.cost_usd,
                span_metadata=span_payload.metadata,
                started_at=span_payload.started_at,
                ended_at=span_payload.ended_at,
            )
        )

    session.add(trace)
    session.commit()
    session.refresh(trace)
    return trace


def list_traces(session: Session, limit: int = 50, environment: str | None = None) -> list[TraceRun]:
    statement: Select[tuple[TraceRun]] = select(TraceRun).order_by(desc(TraceRun.created_at)).limit(limit)
    if environment:
        statement = statement.where(TraceRun.environment == environment)
    return list(session.scalars(statement))


def get_trace(session: Session, trace_id: str) -> TraceRun | None:
    statement = select(TraceRun).where(TraceRun.id == trace_id).options(selectinload(TraceRun.spans))
    return session.scalar(statement)


def get_stats_summary(session: Session, environment: str | None = None) -> dict[str, int | float | None]:
    trace_filters = []
    span_filters = []
    if environment:
        trace_filters.append(TraceRun.environment == environment)
        span_filters.append(TraceRun.environment == environment)

    trace_totals = session.execute(
        select(
            func.count(TraceRun.id),
            func.coalesce(func.sum(TraceRun.total_prompt_tokens), 0),
            func.coalesce(func.sum(TraceRun.total_completion_tokens), 0),
            func.coalesce(func.sum(TraceRun.total_cost_usd), 0.0),
            func.avg(TraceRun.latency_ms),
        ).where(*trace_filters)
    ).one()

    span_count = session.scalar(
        select(func.count(TraceSpan.id)).join(TraceRun).where(*span_filters)
    )
    error_count = session.scalar(
        select(func.count(TraceSpan.id))
        .join(TraceRun)
        .where(TraceSpan.status == "error", *span_filters)
    )

    average_latency_ms = trace_totals[4]
    return {
        "trace_count": trace_totals[0],
        "span_count": span_count or 0,
        "error_count": error_count or 0,
        "total_prompt_tokens": trace_totals[1],
        "total_completion_tokens": trace_totals[2],
        "total_cost_usd": round(trace_totals[3], 8),
        "average_latency_ms": round(average_latency_ms, 2) if average_latency_ms is not None else None,
    }
