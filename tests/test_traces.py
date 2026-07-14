from fastapi.testclient import TestClient

from agentlens.main import app


client = TestClient(app)


def test_create_and_read_trace() -> None:
    response = client.post(
        "/v1/traces",
        json={
            "name": "test-run",
            "environment": "test",
            "spans": [
                {
                    "name": "call-model",
                    "span_type": "llm",
                    "model": "test-model",
                    "prompt_tokens": 10,
                    "completion_tokens": 5,
                    "cost_usd": 0.001,
                }
            ],
        },
    )

    assert response.status_code == 201
    created = response.json()
    assert created["name"] == "test-run"
    assert created["total_prompt_tokens"] == 10
    assert created["total_completion_tokens"] == 5
    assert created["total_cost_usd"] == 0.001

    read_response = client.get(f"/v1/traces/{created['id']}")

    assert read_response.status_code == 200
    fetched = read_response.json()
    assert fetched["id"] == created["id"]
    assert len(fetched["spans"]) == 1


def test_list_traces() -> None:
    response = client.get("/v1/traces?limit=10")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_stats_summary_can_be_filtered_by_environment() -> None:
    response = client.post(
        "/v1/traces",
        json={
            "name": "stats-run",
            "environment": "stats-test",
            "latency_ms": 1200,
            "spans": [
                {
                    "name": "call-model",
                    "span_type": "llm",
                    "prompt_tokens": 30,
                    "completion_tokens": 15,
                    "cost_usd": 0.003,
                },
                {
                    "name": "call-tool",
                    "span_type": "tool",
                    "status": "error",
                    "error": "timeout",
                    "latency_ms": 400,
                },
            ],
        },
    )
    assert response.status_code == 201

    stats_response = client.get("/v1/stats/summary?environment=stats-test")

    assert stats_response.status_code == 200
    stats = stats_response.json()
    assert stats["trace_count"] >= 1
    assert stats["span_count"] >= 2
    assert stats["error_count"] >= 1
    assert stats["total_prompt_tokens"] >= 30
    assert stats["total_completion_tokens"] >= 15
    assert stats["total_cost_usd"] >= 0.003
    assert stats["average_latency_ms"] is not None
