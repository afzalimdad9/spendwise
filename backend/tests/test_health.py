"""
Integration tests for SpendWise health endpoints.

These tests verify that the API can communicate
with the configured PostgreSQL database.
"""

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_root_endpoint():
    """Verify that the API root endpoint is operational."""

    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_database_health():
    """Verify that PostgreSQL is reachable through the API."""

    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "database": "connected",
    }
