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
