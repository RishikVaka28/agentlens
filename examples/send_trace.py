from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1] / "sdk" / "python"))

from agentlens_sdk import AgentLensClient


client = AgentLensClient()
trace = client.create_trace(
    name="support-agent-run",
    environment="dev",
    user_id="user_123",
    session_id="session_abc",
    metadata={"ticket_id": "TCK-1001"},
)

trace.add_span(
    name="classify-ticket",
    span_type="llm",
    model="gpt-4.1-mini",
    provider="openai",
    input="Customer cannot reset password",
    output="password_reset",
    latency_ms=842,
    prompt_tokens=91,
    completion_tokens=12,
    cost_usd=0.00004,
)

trace.add_span(
    name="lookup-account",
    span_type="tool",
    input='{"user_id":"user_123"}',
    output='{"plan":"pro","locked":false}',
    latency_ms=113,
)

created = client.submit_trace(trace)
print(f"created trace: {created['id']}")
