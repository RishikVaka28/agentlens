# AgentLens

Open-source tracing for LLM and AI-agent backends.

AgentLens captures agent runs, spans, tool calls, latency, model metadata, token usage, cost, and errors through a small HTTP API. The goal is to make AI systems easier to debug, evaluate, and improve without needing a heavyweight observability platform on day one.

## What Works Now

- Ingest complete agent traces through `POST /v1/traces`
- Store runs, spans, tool calls, token usage, cost, and errors in Postgres
- Query recent traces through `GET /v1/traces`
- Fetch one trace with nested spans through `GET /v1/traces/{trace_id}`
- Summarize trace volume, cost, latency, and errors through `GET /v1/stats/summary`
- Use a small Python SDK to instrument code
- Run everything locally with Docker Compose

## Quick Start

```bash
cp .env.example .env
docker compose up --build
```

The API will be available at:

```text
http://localhost:8000
```

Open the docs:

```text
http://localhost:8000/docs
```

Fetch aggregate stats for a dashboard:

```text
http://localhost:8000/v1/stats/summary
```

Send an example trace after the API is running:

```bash
make example
```

This uses the project's virtual environment and submits the trace to
`http://localhost:8000` by default.

## Example Payload

```json
{
  "name": "support-agent-run",
  "environment": "dev",
  "user_id": "user_123",
  "session_id": "session_abc",
  "metadata": {
    "ticket_id": "TCK-1001"
  },
  "spans": [
    {
      "name": "classify-ticket",
      "span_type": "llm",
      "model": "gpt-4.1-mini",
      "input": "Customer cannot reset password",
      "output": "password_reset",
      "latency_ms": 842,
      "prompt_tokens": 91,
      "completion_tokens": 12,
      "cost_usd": 0.00004
    }
  ]
}
```

## Project Direction

Near-term roadmap:

- API keys and project-scoped auth
- Dashboard for traces, costs, latency, and failures
- OpenTelemetry export
- Evaluation runs and regression checks
- LangChain, OpenAI Agents SDK, and generic decorator integrations

## Development

Run locally without Docker:

```bash
make install
make dev
```

Run tests:

```bash
make test
```

Run lint:

```bash
make lint
```
