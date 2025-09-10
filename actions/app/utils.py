"""Utility functions for text processing and normalization."""

import re
from typing import Optional, Tuple


def normalize_mood_text(text: str) -> str:
    """Normalize mood text for consistent processing."""
    if not text:
        return ""
    
    # Convert to lowercase and strip whitespace
    text = text.lower().strip()
    
    # Common mood mappings
    mood_mappings = {
        "anxiety": "anxious",
        "worried": "anxious", 
        "nervous": "anxious",
        "stressed": "stressed",
        "overwhelmed": "overwhelmed",
        "sad": "sad",
        "depressed": "sad",
        "down": "sad",
        "blue": "sad",
        "angry": "angry",
        "mad": "angry",
        "frustrated": "angry",
        "irritated": "angry",
        "happy": "happy",
        "good": "happy",
        "great": "happy",
        "fine": "neutral",
        "okay": "neutral",
        "ok": "neutral",
        "meh": "neutral",
        "tired": "low_energy",
        "exhausted": "low_energy",
        "drained": "low_energy",
        "numb": "numb",
        "empty": "numb",
        "disconnected": "numb"
    }
    
    # Check for exact matches first
    if text in mood_mappings:
        return mood_mappings[text]
    
    # Check for partial matches
    for key, value in mood_mappings.items():
        if key in text:
            return value
    
    return text


def infer_intensity(text: str) -> str:
    """Infer intensity level from text."""
    if not text:
        return "medium"
    
    text_lower = text.lower()
    
    # High intensity indicators
    high_intensity_words = [
        "really", "very", "extremely", "incredibly", "totally", "completely",
        "absolutely", "so", "super", "intensely", "overwhelmingly"
    ]
    
    # Low intensity indicators  
    low_intensity_words = [
        "kinda", "kind of", "sort of", "a little", "slightly", "somewhat",
        "a bit", "mildly", "barely", "hardly"
    ]
    
    # Check for high intensity
    for word in high_intensity_words:
        if word in text_lower:
            return "high"
    
    # Check for low intensity
    for word in low_intensity_words:
        if word in text_lower:
            return "low"
    
    return "medium"


def extract_mood_and_intensity(text: str) -> Tuple[str, str]:
    """Extract mood and intensity from text."""
    mood = normalize_mood_text(text)
    intensity = infer_intensity(text)
    return mood, intensity


def safe_string(value: any, max_length: int = 500) -> str:
    """Safely convert value to string with length limit."""
    if value is None:
        return ""
    
    text = str(value).strip()
    if len(text) > max_length:
        text = text[:max_length] + "..."
    
    return text


def is_valid_user_id(user_id: str) -> bool:
    """Validate user ID format."""
    if not user_id or not isinstance(user_id, str):
        return False
    
    # Basic validation - alphanumeric and common separators
    if not re.match(r'^[a-zA-Z0-9_-]+$', user_id):
        return False
    
    # Length check
    if len(user_id) < 1 or len(user_id) > 100:
        return False
    
    return True


def sanitize_text(text: str) -> str:
    """Sanitize text input for safety."""
    if not text:
        return ""
    
    # Remove potentially harmful characters
    text = re.sub(r'[<>"\']', '', text)
    
    # Limit length
    text = text[:1000]
    
    return text.strip()
