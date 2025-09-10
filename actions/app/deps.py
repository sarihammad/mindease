"""Dependency injection and singletons."""

import os
from typing import Optional
from .logging_store import LoggingStore
from .crisis import CrisisDetector


class Dependencies:
    """Singleton container for application dependencies."""
    
    _instance = None
    _logging_store: Optional[LoggingStore] = None
    _crisis_detector: Optional[CrisisDetector] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(Dependencies, cls).__new__(cls)
        return cls._instance
    
    @property
    def logging_store(self) -> LoggingStore:
        """Get logging store instance."""
        if self._logging_store is None:
            db_url = os.getenv("DB_URL", "sqlite:///./data/moodlogs.sqlite")
            self._logging_store = LoggingStore(db_url)
        return self._logging_store
    
    @property
    def crisis_detector(self) -> CrisisDetector:
        """Get crisis detector instance."""
        if self._crisis_detector is None:
            resource_file = os.getenv("CRISIS_RESOURCE_FILE", "./resources/crisis_resources.sample.json")
            self._crisis_detector = CrisisDetector(resource_file)
        return self._crisis_detector
    
    def get_config(self) -> dict:
        """Get application configuration."""
        return {
            "rasa_port": int(os.getenv("RASA_PORT", "5005")),
            "actions_port": int(os.getenv("ACTIONS_PORT", "5055")),
            "env": os.getenv("ENV", "dev"),
            "log_level": os.getenv("LOG_LEVEL", "INFO"),
            "allow_logging": os.getenv("ALLOW_LOGGING", "false").lower() == "true",
            "embedding_model": os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"),
            "disable_telegram": os.getenv("DISABLE_TELEGRAM", "true").lower() == "true"
        }


# Global dependencies instance
deps = Dependencies()
