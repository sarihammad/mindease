"""Crisis detection and resource routing."""

import json
import os
from typing import Dict, List, Optional, Tuple
from pathlib import Path


class CrisisDetector:
    """Detects crisis situations and provides appropriate resources."""
    
    def __init__(self, resource_file: str = None):
        """Initialize with crisis resource file."""
        self.resource_file = resource_file or os.getenv(
            "CRISIS_RESOURCE_FILE", 
            "./resources/crisis_resources.sample.json"
        )
        self.resources = self._load_resources()
        
        # Crisis keywords for detection
        self.self_harm_keywords = [
            "hurt myself", "self harm", "cut myself", "suicide", "kill myself",
            "end it all", "don't want to live", "want to die", "harm myself",
            "self injury", "suicidal", "ending my life"
        ]
        
        self.harm_others_keywords = [
            "hurt someone", "harm others", "hurt them", "violence", "attack",
            "going to hurt", "want to hurt", "harm someone", "violent thoughts"
        ]
    
    def _load_resources(self) -> Dict:
        """Load crisis resources from JSON file."""
        try:
            resource_path = Path(self.resource_file)
            if resource_path.exists():
                with open(resource_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError, IOError) as e:
            print(f"Warning: Could not load crisis resources: {e}")
        
        # Fallback resources
        return {
            "US": {
                "emergency": "911",
                "crisis": "988 (Suicide & Crisis Lifeline)",
                "resources": [
                    {"name": "National Suicide Prevention Lifeline", "number": "988", "url": "https://suicidepreventionlifeline.org"},
                    {"name": "Crisis Text Line", "number": "Text HOME to 741741", "url": "https://www.crisistextline.org"}
                ]
            },
            "default": {
                "emergency": "Local emergency services",
                "crisis": "Local crisis hotline",
                "resources": [
                    {"name": "Emergency Services", "number": "Local emergency number", "url": ""}
                ]
            }
        }
    
    def detect_crisis(self, text: str) -> Tuple[Optional[str], float]:
        """
        Detect crisis type and confidence level.
        
        Args:
            text: User input text to analyze
            
        Returns:
            Tuple of (crisis_type, confidence) where crisis_type is None, "self_harm", or "harm_others"
        """
        text_lower = text.lower()
        
        # Check for self-harm indicators
        self_harm_matches = sum(1 for keyword in self.self_harm_keywords if keyword in text_lower)
        if self_harm_matches > 0:
            confidence = min(0.9, 0.5 + (self_harm_matches * 0.2))
            return "self_harm", confidence
        
        # Check for harm to others indicators
        harm_others_matches = sum(1 for keyword in self.harm_others_keywords if keyword in text_lower)
        if harm_others_matches > 0:
            confidence = min(0.9, 0.5 + (harm_others_matches * 0.2))
            return "harm_others", confidence
        
        return None, 0.0
    
    def get_crisis_message(self, crisis_type: str, country: str = "default") -> str:
        """Get appropriate crisis response message."""
        if crisis_type == "self_harm":
            return (
                "I'm really concerned about what you're sharing. Your safety is the most important thing right now. "
                "Please reach out to someone you trust or contact emergency services immediately. "
                "You don't have to go through this alone, and there are people who want to help you."
            )
        elif crisis_type == "harm_others":
            return (
                "I'm concerned about what you're sharing regarding thoughts of harming others. "
                "Please contact emergency services or a mental health professional immediately. "
                "There are resources available to help you work through these feelings safely."
            )
        else:
            return "Please contact emergency services or a mental health professional immediately."
    
    def get_resources(self, country: str = "default") -> List[Dict]:
        """Get crisis resources for a specific country."""
        country_resources = self.resources.get(country, self.resources.get("default", {}))
        return country_resources.get("resources", [])
    
    def get_emergency_number(self, country: str = "default") -> str:
        """Get emergency number for a specific country."""
        country_resources = self.resources.get(country, self.resources.get("default", {}))
        return country_resources.get("emergency", "Local emergency services")
    
    def get_crisis_number(self, country: str = "default") -> str:
        """Get crisis hotline number for a specific country."""
        country_resources = self.resources.get(country, self.resources.get("default", {}))
        return country_resources.get("crisis", "Local crisis hotline")


# Global instance
crisis_detector = CrisisDetector()
