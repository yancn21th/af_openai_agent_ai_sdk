from fastapi.testclient import TestClient

from agent_backend.main import app


def test_health_returns_backend_readiness_payload() -> None:
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["service"] == "agent-backend"
    assert payload["checked_at"]
