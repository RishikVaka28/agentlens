from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.orm import Session

from agentlens.config import settings
from agentlens.database import Base, engine, get_session
from agentlens.schemas import HealthRead, StatsSummary, TraceCreate, TraceRead, TraceSummary
from agentlens.services import create_trace, get_stats_summary, get_trace, list_traces

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AgentLens",
    summary="Tracing API for LLM and AI-agent backends.",
    version="0.1.0",
)


@app.get("/health", response_model=HealthRead)
def health() -> HealthRead:
    return HealthRead(status="ok", environment=settings.agentlens_env)


@app.post("/v1/traces", response_model=TraceRead, status_code=status.HTTP_201_CREATED)
def ingest_trace(payload: TraceCreate, session: Session = Depends(get_session)) -> TraceRead:
    return TraceRead.model_validate(create_trace(session, payload))


@app.get("/v1/traces", response_model=list[TraceSummary])
def read_traces(
    limit: int = Query(default=50, ge=1, le=200),
    environment: str | None = None,
    session: Session = Depends(get_session),
) -> list[TraceSummary]:
    return [TraceSummary.model_validate(trace) for trace in list_traces(session, limit, environment)]


@app.get("/v1/traces/{trace_id}", response_model=TraceRead)
def read_trace(trace_id: str, session: Session = Depends(get_session)) -> TraceRead:
    trace = get_trace(session, trace_id)
    if trace is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trace not found")
    return TraceRead.model_validate(trace)


@app.get("/v1/stats/summary", response_model=StatsSummary)
def read_stats_summary(
    environment: str | None = None,
    session: Session = Depends(get_session),
) -> StatsSummary:
    return StatsSummary.model_validate(get_stats_summary(session, environment))
