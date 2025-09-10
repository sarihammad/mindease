"""Test coping strategy selection."""

import pytest
from fastapi.testclient import TestClient
from actions.app.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


def test_coping_strategy_anxious_high(client):
    """Test coping strategy for high anxiety."""
    response = client.post("/coping", json={
        "mood_label": "anxious",
        "intensity": "high"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["title"] == "4-7-8 breathing"
    assert data["eta_minutes"] == 2
    assert len(data["steps"]) == 4
    assert "Inhale through nose for 4 seconds" in data["steps"]
    assert data["note"] is not None


def test_coping_strategy_sad_medium(client):
    """Test coping strategy for medium sadness."""
    response = client.post("/coping", json={
        "mood_label": "sad",
        "intensity": "medium"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["title"] == "2-min activation"
    assert data["eta_minutes"] == 2
    assert len(data["steps"]) == 4
    assert "Stand and stretch" in data["steps"]


def test_coping_strategy_angry_high(client):
    """Test coping strategy for high anger."""
    response = client.post("/coping", json={
        "mood_label": "angry",
        "intensity": "high"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["title"] == "90-second wave"
    assert data["eta_minutes"] == 2
    assert len(data["steps"]) == 4
    assert "Notice your feet on the floor" in data["steps"]


def test_coping_strategy_fallback(client):
    """Test coping strategy fallback for unknown mood."""
    response = client.post("/coping", json={
        "mood_label": "unknown_mood",
        "intensity": "unknown"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["title"] == "Your choice"
    assert data["eta_minutes"] == 2
    assert len(data["steps"]) >= 1


def test_coping_strategy_empty_request(client):
    """Test coping strategy with empty request."""
    response = client.post("/coping", json={})
    
    assert response.status_code == 200
    data = response.json()
    
    # Should return fallback strategy
    assert "title" in data
    assert "eta_minutes" in data
    assert "steps" in data


def test_coping_strategy_with_stressor(client):
    """Test coping strategy with stressor type."""
    response = client.post("/coping", json={
        "mood_label": "stressed",
        "intensity": "high",
        "stressor_type": "work pressure"
    })
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["title"] == "Progressive muscle relaxation"
    assert data["eta_minutes"] == 3
    assert len(data["steps"]) == 5
