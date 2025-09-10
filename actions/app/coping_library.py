"""Coping strategies library with evidence-informed micro-exercises."""

from typing import Dict, Tuple, List


COPING: Dict[Tuple[str, str], dict] = {
    ("anxious", "high"): {
        "title": "4-7-8 breathing",
        "eta_minutes": 2,
        "steps": [
            "Inhale through nose for 4 seconds",
            "Hold breath for 7 seconds", 
            "Exhale through mouth for 8 seconds",
            "Repeat for 4 rounds"
        ],
        "note": "Short, physiological reset. If dizzy, return to normal breathing."
    },
    
    ("anxious", "medium"): {
        "title": "5-4-3-2-1 grounding",
        "eta_minutes": 2,
        "steps": [
            "Name 5 things you can see",
            "Name 4 things you can feel",
            "Name 3 things you can hear",
            "Name 2 things you can smell",
            "Name 1 thing you can taste"
        ],
        "note": "Bring attention to present sensations."
    },
    
    ("anxious", "low"): {
        "title": "Box breathing",
        "eta_minutes": 1,
        "steps": [
            "Inhale for 4 seconds",
            "Hold for 4 seconds",
            "Exhale for 4 seconds",
            "Hold for 4 seconds",
            "Repeat 3-4 times"
        ],
        "note": "Simple, calming breathing pattern."
    },
    
    ("sad", "high"): {
        "title": "Gentle movement",
        "eta_minutes": 3,
        "steps": [
            "Stand and stretch arms overhead",
            "Take 5 slow, deep breaths",
            "Gently roll shoulders back",
            "Walk around the room for 1 minute"
        ],
        "note": "Movement can help lift mood naturally."
    },
    
    ("sad", "medium"): {
        "title": "2-min activation",
        "eta_minutes": 2,
        "steps": [
            "Stand and stretch",
            "Drink a glass of water",
            "Open a window or step outside",
            "Take 10 slow breaths"
        ],
        "note": "Tiny actions can lift energy a notch."
    },
    
    ("angry", "high"): {
        "title": "90-second wave",
        "eta_minutes": 2,
        "steps": [
            "Notice your feet on the floor",
            "Unclench your jaw and shoulders",
            "Take longer exhales for 90 seconds",
            "Count backwards from 10 slowly"
        ],
        "note": "Anger peaks then eases; ride the wave."
    },
    
    ("angry", "medium"): {
        "title": "Cool down technique",
        "eta_minutes": 2,
        "steps": [
            "Splash cool water on your face",
            "Take 5 deep breaths",
            "Name 3 things you're grateful for",
            "Stretch your arms and shoulders"
        ],
        "note": "Physical cooling can help emotional regulation."
    },
    
    ("stressed", "high"): {
        "title": "Progressive muscle relaxation",
        "eta_minutes": 3,
        "steps": [
            "Tense your shoulders for 5 seconds",
            "Release and notice the difference",
            "Tense your hands for 5 seconds",
            "Release and breathe deeply",
            "Repeat with feet and jaw"
        ],
        "note": "Tension and release helps the body relax."
    },
    
    ("stressed", "medium"): {
        "title": "Mindful pause",
        "eta_minutes": 2,
        "steps": [
            "Stop what you're doing",
            "Take 3 deep breaths",
            "Name one thing you can control right now",
            "Take one small action toward that"
        ],
        "note": "Pausing helps break the stress cycle."
    },
    
    ("overwhelmed", "high"): {
        "title": "Temperature change",
        "eta_minutes": 2,
        "steps": [
            "Splash cool water on your face",
            "Hold an ice cube for 30 seconds",
            "Take 5 deep breaths",
            "Tidy one small area (2 minutes)"
        ],
        "note": "Temperature change can reset your nervous system."
    },
    
    ("overwhelmed", "medium"): {
        "title": "One thing at a time",
        "eta_minutes": 2,
        "steps": [
            "Write down everything on your mind",
            "Circle the most urgent item",
            "Focus only on that one thing",
            "Take one small step toward it"
        ],
        "note": "Breaking things down makes them manageable."
    },
    
    ("numb", "medium"): {
        "title": "Sensory activation",
        "eta_minutes": 2,
        "steps": [
            "Hold something with an interesting texture",
            "Listen to a favorite song for 1 minute",
            "Eat something with a strong flavor",
            "Take 5 deep breaths"
        ],
        "note": "Engaging your senses can help you feel more present."
    },
    
    ("sleep_issue", "medium"): {
        "title": "Sleep preparation",
        "eta_minutes": 10,
        "steps": [
            "Turn off screens 30 minutes before bed",
            "Dim the lights in your room",
            "Do a 10-minute body scan meditation",
            "Keep your bedroom cool and dark"
        ],
        "note": "Good sleep hygiene supports better rest."
    },
    
    ("low_energy", "medium"): {
        "title": "Energy boost",
        "eta_minutes": 3,
        "steps": [
            "Drink a glass of water",
            "Do 10 jumping jacks or stretches",
            "Step outside for fresh air",
            "Eat a small, healthy snack"
        ],
        "note": "Small actions can help increase energy naturally."
    }
}


def select_coping_strategy(mood: str, intensity: str) -> dict:
    """
    Select appropriate coping strategy based on mood and intensity.
    
    Args:
        mood: The mood label (anxious, sad, angry, etc.)
        intensity: The intensity level (high, medium, low)
    
    Returns:
        Dictionary with coping strategy details
    """
    # Normalize inputs
    mood = (mood or "anxious").lower().strip()
    intensity = (intensity or "medium").lower().strip()
    
    # Try exact match first
    key = (mood, intensity)
    if key in COPING:
        return COPING[key]
    
    # Try with medium intensity if high/low not found
    if intensity in ["high", "low"]:
        fallback_key = (mood, "medium")
        if fallback_key in COPING:
            return COPING[fallback_key]
    
    # Try with anxious as fallback mood
    fallback_key = ("anxious", intensity)
    if fallback_key in COPING:
        return COPING[fallback_key]
    
    # Default fallback
    return {
        "title": "Your choice",
        "eta_minutes": 2,
        "steps": [
            "Would you prefer a grounding exercise or talking about what's causing this?",
            "I can offer breathing techniques or we can explore the stressor together"
        ],
        "note": "We can try a quick exercise or explore what's on your mind."
    }


def get_available_moods() -> List[str]:
    """Get list of available mood labels."""
    return list(set(mood for mood, _ in COPING.keys()))


def get_available_intensities() -> List[str]:
    """Get list of available intensity levels."""
    return list(set(intensity for _, intensity in COPING.keys()))
