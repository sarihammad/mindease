"""Test FastAPI action server health endpoint."""

import pytest
from fastapi.testclient import TestClient
from actions.app.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


def test_health_endpoint(client):
    """Test health check endpoint."""
    response = client.get("/healthz")
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "ok"
    assert data["version"] == "0.1.0"


def test_health_endpoint_structure(client):
    """Test health endpoint response structure."""
    response = client.get("/healthz")
    data = response.json()
    
    # Check required fields
    assert "status" in data
    assert "version" in data
    
    # Check field types
    assert isinstance(data["status"], str)
    assert isinstance(data["version"], str)
