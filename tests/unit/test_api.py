import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from api.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_health_check(client):
    """Health endpoint phải trả về 200 OK."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "version" in data


def test_chat_requires_message(client):
    """Chat endpoint phải từ chối request thiếu message."""
    response = client.post("/v1/chat", json={})
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_chat_returns_response(client):
    """Chat endpoint phải trả về response hợp lệ."""
    with patch("api.routes.chat.build_orchestrator") as mock_build:
        mock_graph = AsyncMock()
        mock_graph.ainvoke = AsyncMock(return_value={
            "response": "Xin chào!",
            "messages": [],
        })
        mock_build.return_value = mock_graph

        response = client.post("/v1/chat", json={
            "message": "Xin chào",
            "session_id": "test-session",
        })

    assert response.status_code == 200
    data = response.json()
    assert "response" in data
    assert "session_id" in data
