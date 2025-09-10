"""Pydantic models for API requests and responses."""

from typing import List, Optional
from pydantic import BaseModel


class CopingRequest(BaseModel):
    """Request for coping strategy selection."""
    mood_label: Optional[str] = None
    intensity: Optional[str] = None
    stressor_type: Optional[str] = None


class CopingResponse(BaseModel):
    """Response with coping strategy details."""
    title: str
    eta_minutes: int
    steps: List[str]
    note: Optional[str] = None


class CrisisRequest(BaseModel):
    """Request for crisis detection."""
    text: str
    user_id: Optional[str] = None


class CrisisResponse(BaseModel):
    """Response for crisis detection."""
    is_crisis: bool
    crisis_type: Optional[str] = None
    confidence: float
    message: str
    resources: List[dict] = []


class LogEntry(BaseModel):
    """Mood log entry."""
    user_id: str
    mood_label: str
    intensity: Optional[str] = None
    stressor_type: Optional[str] = None
    notes: Optional[str] = None
    consent_logging: bool = False


class DeleteRequest(BaseModel):
    """Request to delete user data."""
    user_id: str


class WeeklySummaryRequest(BaseModel):
    """Request for weekly mood summary."""
    user_id: str


class WeeklySummaryResponse(BaseModel):
    """Weekly mood summary response."""
    user_id: str
    week_start: str
    mood_counts: dict
    most_common_mood: str
    coping_suggestions: List[str]


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str = "0.1.0"
