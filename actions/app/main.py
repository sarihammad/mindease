"""FastAPI action server main application."""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any
import os

from .schemas import (
    CopingRequest, CopingResponse, CrisisRequest, CrisisResponse,
    LogEntry, DeleteRequest, WeeklySummaryRequest, WeeklySummaryResponse,
    HealthResponse
)
from .coping_library import select_coping_strategy
from .crisis import crisis_detector
from .logging_store import logging_store
from .deps import deps
from .utils import extract_mood_and_intensity, is_valid_user_id, sanitize_text


app = FastAPI(
    title="Wellbeing Check-in Bot Actions",
    description="FastAPI action server for mental health check-ins bot",
    version="0.1.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/healthz", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(status="ok")


@app.post("/coping", response_model=CopingResponse)
async def get_coping_strategy(request: CopingRequest):
    """Get coping strategy based on mood and intensity."""
    try:
        # Use provided values or extract from text if available
        mood = request.mood_label
        intensity = request.intensity
        
        # If mood not provided, try to infer from stressor_type
        if not mood and request.stressor_type:
            mood, _ = extract_mood_and_intensity(request.stressor_type)
        
        # Get coping strategy
        strategy = select_coping_strategy(mood, intensity)
        
        return CopingResponse(
            title=strategy["title"],
            eta_minutes=strategy["eta_minutes"],
            steps=strategy["steps"],
            note=strategy.get("note")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting coping strategy: {str(e)}")


@app.post("/crisis", response_model=CrisisResponse)
async def detect_crisis(request: CrisisRequest):
    """Detect crisis situation and provide resources."""
    try:
        text = sanitize_text(request.text)
        user_id = request.user_id or "anonymous"
        
        # Detect crisis
        crisis_type, confidence = crisis_detector.detect_crisis(text)
        
        if crisis_type:
            # Get crisis message and resources
            message = crisis_detector.get_crisis_message(crisis_type)
            resources = crisis_detector.get_resources()
            emergency_number = crisis_detector.get_emergency_number()
            
            return CrisisResponse(
                is_crisis=True,
                crisis_type=crisis_type,
                confidence=confidence,
                message=message,
                resources=[
                    {"name": "Emergency Services", "number": emergency_number, "type": "emergency"},
                    *resources
                ]
            )
        else:
            return CrisisResponse(
                is_crisis=False,
                crisis_type=None,
                confidence=0.0,
                message="No crisis detected. How can I help you today?",
                resources=[]
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error detecting crisis: {str(e)}")


@app.post("/log")
async def log_mood(entry: LogEntry):
    """Log mood entry (if consent given)."""
    try:
        if not is_valid_user_id(entry.user_id):
            raise HTTPException(status_code=400, detail="Invalid user ID")
        
        # Only log if consent is given
        if not entry.consent_logging:
            return {"message": "No consent for logging, entry not saved"}
        
        success = logging_store.log_mood(
            user_id=entry.user_id,
            mood_label=sanitize_text(entry.mood_label),
            intensity=sanitize_text(entry.intensity) if entry.intensity else None,
            stressor_type=sanitize_text(entry.stressor_type) if entry.stressor_type else None,
            notes=sanitize_text(entry.notes) if entry.notes else None,
            consent_logging=entry.consent_logging
        )
        
        if success:
            return {"message": "Mood logged successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to log mood")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error logging mood: {str(e)}")


@app.post("/summary/weekly", response_model=WeeklySummaryResponse)
async def get_weekly_summary(request: WeeklySummaryRequest):
    """Get weekly mood summary for user."""
    try:
        if not is_valid_user_id(request.user_id):
            raise HTTPException(status_code=400, detail="Invalid user ID")
        
        summary = logging_store.get_weekly_summary(request.user_id)
        
        # Generate coping suggestions based on most common mood
        coping_suggestions = []
        if summary["most_common_mood"] != "No data":
            strategy = select_coping_strategy(summary["most_common_mood"], "medium")
            coping_suggestions.append(f"Try {strategy['title']} when feeling {summary['most_common_mood']}")
        
        return WeeklySummaryResponse(
            user_id=summary["user_id"],
            week_start=summary["week_start"],
            mood_counts=summary["mood_counts"],
            most_common_mood=summary["most_common_mood"],
            coping_suggestions=coping_suggestions
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting weekly summary: {str(e)}")


@app.post("/delete")
async def delete_user_data(request: DeleteRequest):
    """Delete all user data (GDPR compliance)."""
    try:
        if not is_valid_user_id(request.user_id):
            raise HTTPException(status_code=400, detail="Invalid user ID")
        
        success = logging_store.delete_user_data(request.user_id)
        
        if success:
            return {"message": "User data deleted successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to delete user data")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting user data: {str(e)}")


@app.post("/consent")
async def update_consent(user_id: str, consent: bool):
    """Update user's logging consent."""
    try:
        if not is_valid_user_id(user_id):
            raise HTTPException(status_code=400, detail="Invalid user ID")
        
        success = logging_store.update_consent(user_id, consent)
        
        if success:
            return {"message": f"Consent updated to {consent}"}
        else:
            raise HTTPException(status_code=500, detail="Failed to update consent")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating consent: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("ACTIONS_PORT", "5055"))
    uvicorn.run(app, host="0.0.0.0", port=port)
