"""SQLAlchemy models and CRUD operations for mood logging."""

import os
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError


Base = declarative_base()


class User(Base):
    """User model for tracking consent and basic info."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True, nullable=False)
    consent_logging = Column(Boolean, default=False)
    country = Column(String, default="default")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class MoodLog(Base):
    """Mood log entry model."""
    __tablename__ = "mood_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    mood_label = Column(String, nullable=False)
    intensity = Column(String)
    stressor_type = Column(String)
    notes = Column(Text)
    consent_logging = Column(Boolean, default=False)
    
    # Foreign key relationship
    user = Column(String, nullable=False)  # References User.user_id


class LoggingStore:
    """Database operations for mood logging."""
    
    def __init__(self, db_url: str = None):
        """Initialize database connection."""
        self.db_url = db_url or os.getenv("DB_URL", "sqlite:///./data/moodlogs.sqlite")
        self.engine = create_engine(self.db_url, echo=False)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        
        # Create tables
        Base.metadata.create_all(bind=self.engine)
    
    def get_session(self) -> Session:
        """Get database session."""
        return self.SessionLocal()
    
    def create_user(self, user_id: str, consent_logging: bool = False, country: str = "default") -> bool:
        """Create or update user record."""
        try:
            with self.get_session() as session:
                user = session.query(User).filter(User.user_id == user_id).first()
                if user:
                    user.consent_logging = consent_logging
                    user.country = country
                    user.updated_at = datetime.utcnow()
                else:
                    user = User(
                        user_id=user_id,
                        consent_logging=consent_logging,
                        country=country
                    )
                    session.add(user)
                
                session.commit()
                return True
        except SQLAlchemyError as e:
            print(f"Error creating user: {e}")
            return False
    
    def log_mood(
        self, 
        user_id: str, 
        mood_label: str, 
        intensity: str = None,
        stressor_type: str = None,
        notes: str = None,
        consent_logging: bool = False
    ) -> bool:
        """Log a mood entry."""
        try:
            with self.get_session() as session:
                # Check if user exists and has consent
                user = session.query(User).filter(User.user_id == user_id).first()
                if not user:
                    # Create user if doesn't exist
                    self.create_user(user_id, consent_logging)
                elif not user.consent_logging and not consent_logging:
                    # Don't log if no consent
                    return False
                
                # Create mood log entry
                mood_log = MoodLog(
                    user_id=user_id,
                    mood_label=mood_label,
                    intensity=intensity,
                    stressor_type=stressor_type,
                    notes=notes,
                    consent_logging=consent_logging
                )
                
                session.add(mood_log)
                session.commit()
                return True
        except SQLAlchemyError as e:
            print(f"Error logging mood: {e}")
            return False
    
    def get_user_moods(self, user_id: str, days: int = 7) -> List[Dict[str, Any]]:
        """Get user's mood logs for specified days."""
        try:
            with self.get_session() as session:
                since_date = datetime.utcnow() - timedelta(days=days)
                logs = session.query(MoodLog).filter(
                    MoodLog.user_id == user_id,
                    MoodLog.timestamp >= since_date,
                    MoodLog.consent_logging == True
                ).order_by(MoodLog.timestamp.desc()).all()
                
                return [
                    {
                        "id": log.id,
                        "timestamp": log.timestamp.isoformat(),
                        "mood_label": log.mood_label,
                        "intensity": log.intensity,
                        "stressor_type": log.stressor_type,
                        "notes": log.notes
                    }
                    for log in logs
                ]
        except SQLAlchemyError as e:
            print(f"Error getting user moods: {e}")
            return []
    
    def get_weekly_summary(self, user_id: str) -> Dict[str, Any]:
        """Get weekly mood summary for user."""
        try:
            with self.get_session() as session:
                since_date = datetime.utcnow() - timedelta(days=7)
                logs = session.query(MoodLog).filter(
                    MoodLog.user_id == user_id,
                    MoodLog.timestamp >= since_date,
                    MoodLog.consent_logging == True
                ).all()
                
                if not logs:
                    return {
                        "user_id": user_id,
                        "week_start": since_date.isoformat(),
                        "mood_counts": {},
                        "most_common_mood": "No data",
                        "total_entries": 0
                    }
                
                # Count moods
                mood_counts = {}
                for log in logs:
                    mood = log.mood_label
                    mood_counts[mood] = mood_counts.get(mood, 0) + 1
                
                most_common_mood = max(mood_counts.items(), key=lambda x: x[1])[0] if mood_counts else "No data"
                
                return {
                    "user_id": user_id,
                    "week_start": since_date.isoformat(),
                    "mood_counts": mood_counts,
                    "most_common_mood": most_common_mood,
                    "total_entries": len(logs)
                }
        except SQLAlchemyError as e:
            print(f"Error getting weekly summary: {e}")
            return {
                "user_id": user_id,
                "week_start": (datetime.utcnow() - timedelta(days=7)).isoformat(),
                "mood_counts": {},
                "most_common_mood": "Error",
                "total_entries": 0
            }
    
    def delete_user_data(self, user_id: str) -> bool:
        """Delete all data for a user (GDPR compliance)."""
        try:
            with self.get_session() as session:
                # Delete mood logs
                session.query(MoodLog).filter(MoodLog.user_id == user_id).delete()
                
                # Delete user record
                session.query(User).filter(User.user_id == user_id).delete()
                
                session.commit()
                return True
        except SQLAlchemyError as e:
            print(f"Error deleting user data: {e}")
            return False
    
    def update_consent(self, user_id: str, consent: bool) -> bool:
        """Update user's logging consent."""
        try:
            with self.get_session() as session:
                user = session.query(User).filter(User.user_id == user_id).first()
                if user:
                    user.consent_logging = consent
                    user.updated_at = datetime.utcnow()
                    session.commit()
                    return True
                return False
        except SQLAlchemyError as e:
            print(f"Error updating consent: {e}")
            return False


# Global instance
logging_store = LoggingStore()
