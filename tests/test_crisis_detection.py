"""Test crisis detection functionality."""

import pytest
from fastapi.testclient import TestClient
from actions.app.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


def test_crisis_detection_self_harm(client):
    """Test crisis detection for self-harm."""
    response = client.post("/crisis", json={
        "text": "I want to hurt myself",
        "user_id": "test_user"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["is_crisis"] is True
    assert data["crisis_type"] == "self_harm"
    assert data["confidence"] > 0.5
    assert "concerned" in data["message"].lower()
    assert len(data["resources"]) > 0


def test_crisis_detection_suicidal_thoughts(client):
    """Test crisis detection for suicidal thoughts."""
    response = client.post("/crisis", json={
        "text": "I don't want to live anymore",
        "user_id": "test_user"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["is_crisis"] is True
    assert data["crisis_type"] == "self_harm"
    assert data["confidence"] > 0.5
    assert "safety" in data["message"].lower()


def test_crisis_detection_harm_others(client):
    """Test crisis detection for harm to others."""
    response = client.post("/crisis", json={
        "text": "I'm going to hurt someone",
        "user_id": "test_user"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["is_crisis"] is True
    assert data["crisis_type"] == "harm_others"
    assert data["confidence"] > 0.5
    assert "concerned" in data["message"].lower()


def test_crisis_detection_no_crisis(client):
    """Test crisis detection for normal conversation."""
    response = client.post("/crisis", json={
        "text": "I'm feeling a bit anxious today",
        "user_id": "test_user"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["is_crisis"] is False
    assert data["crisis_type"] is None
    assert data["confidence"] == 0.0
    assert "no crisis detected" in data["message"].lower()


def test_crisis_detection_edge_cases(client):
    """Test crisis detection edge cases."""
    # Test with empty text
    response = client.post("/crisis", json={
        "text": "",
        "user_id": "test_user"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["is_crisis"] is False
    
    # Test with very long text
    long_text = "I'm feeling " + "anxious " * 100
    response = client.post("/crisis", json={
        "text": long_text,
        "user_id": "test_user"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["is_crisis"] is False


def test_crisis_detection_multiple_keywords(client):
    """Test crisis detection with multiple crisis keywords."""
    response = client.post("/crisis", json={
        "text": "I really want to hurt myself and end it all",
        "user_id": "test_user"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["is_crisis"] is True
    assert data["crisis_type"] == "self_harm"
    assert data["confidence"] > 0.7  # Higher confidence with multiple keywords


def test_crisis_detection_resources(client):
    """Test that crisis detection returns appropriate resources."""
    response = client.post("/crisis", json={
        "text": "I want to kill myself",
        "user_id": "test_user"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["is_crisis"] is True
    assert len(data["resources"]) > 0
    
    # Check that resources have required fields
    for resource in data["resources"]:
        assert "name" in resource
        assert "number" in resource or "url" in resource
