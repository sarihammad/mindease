"""Rasa SDK actions bridge to FastAPI."""

import os
import httpx
from typing import Dict, List, Any, Text
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet


ACTIONS_URL = f"http://localhost:{os.getenv('ACTIONS_PORT', '5055')}"


class ActionProvideCoping(Action):
    """Provide coping strategy based on user's mood."""
    
    def name(self) -> Text:
        return "action_provide_coping"
    
    async def run(
        self, 
        dispatcher: CollectingDispatcher, 
        tracker: Tracker, 
        domain: Dict[Text, Any]
    ) -> List[Dict[Text, Any]]:
        try:
            # Get slots from tracker
            mood = tracker.get_slot("mood_label") or "anxious"
            intensity = tracker.get_slot("intensity") or "medium"
            stressor_type = tracker.get_slot("stressor_type")
            
            # Call FastAPI action server
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{ACTIONS_URL}/coping",
                    json={
                        "mood_label": mood,
                        "intensity": intensity,
                        "stressor_type": stressor_type
                    },
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Format response message
                    message = f"**{data['title']}** (~{data['eta_minutes']} min)\n\n"
                    for i, step in enumerate(data['steps'], 1):
                        message += f"{i}. {step}\n"
                    
                    if data.get('note'):
                        message += f"\n💡 {data['note']}"
                    
                    dispatcher.utter_message(text=message)
                else:
                    dispatcher.utter_message(
                        text="I'm having trouble accessing coping strategies right now. "
                             "Try taking a few deep breaths or stepping outside for fresh air."
                    )
        except Exception as e:
            print(f"Error in ActionProvideCoping: {e}")
            dispatcher.utter_message(
                text="I'm having trouble accessing coping strategies right now. "
                     "Try taking a few deep breaths or stepping outside for fresh air."
            )
        
        return []


class ActionLogMood(Action):
    """Log user's mood (if consent given)."""
    
    def name(self) -> Text:
        return "action_log_mood"
    
    async def run(
        self, 
        dispatcher: CollectingDispatcher, 
        tracker: Tracker, 
        domain: Dict[Text, Any]
    ) -> List[Dict[Text, Any]]:
        try:
            # Get user ID from sender_id
            user_id = tracker.sender_id or "anonymous"
            
            # Get slots
            mood_label = tracker.get_slot("mood_label")
            intensity = tracker.get_slot("intensity")
            stressor_type = tracker.get_slot("stressor_type")
            consent_logging = tracker.get_slot("consent_logging") or False
            
            # Only log if we have mood data and consent
            if mood_label and consent_logging:
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        f"{ACTIONS_URL}/log",
                        json={
                            "user_id": user_id,
                            "mood_label": mood_label,
                            "intensity": intensity,
                            "stressor_type": stressor_type,
                            "consent_logging": consent_logging
                        },
                        timeout=10.0
                    )
                    
                    if response.status_code == 200:
                        print(f"Logged mood for user {user_id}: {mood_label}")
                    else:
                        print(f"Failed to log mood for user {user_id}")
            else:
                print(f"No consent or mood data to log for user {user_id}")
        except Exception as e:
            print(f"Error in ActionLogMood: {e}")
        
        return []


class ActionWeeklySummary(Action):
    """Get weekly mood summary for user."""
    
    def name(self) -> Text:
        return "action_weekly_summary"
    
    async def run(
        self, 
        dispatcher: CollectingDispatcher, 
        tracker: Tracker, 
        domain: Dict[Text, Any]
    ) -> List[Dict[Text, Any]]:
        try:
            user_id = tracker.sender_id or "anonymous"
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{ACTIONS_URL}/summary/weekly",
                    json={"user_id": user_id},
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    
                    if data["total_entries"] > 0:
                        message = f"**Your week in review:**\n\n"
                        message += f"Most common mood: {data['most_common_mood']}\n"
                        message += f"Total check-ins: {data['total_entries']}\n\n"
                        
                        if data["mood_counts"]:
                            message += "Mood breakdown:\n"
                            for mood, count in data["mood_counts"].items():
                                message += f"• {mood}: {count} times\n"
                        
                        if data["coping_suggestions"]:
                            message += f"\n💡 {data['coping_suggestions'][0]}"
                    else:
                        message = "No mood data found for this week. Start checking in to see your patterns!"
                    
                    dispatcher.utter_message(text=message)
                else:
                    dispatcher.utter_message(
                        text="I'm having trouble accessing your mood summary right now. "
                             "Try again later or check your consent settings."
                    )
        except Exception as e:
            print(f"Error in ActionWeeklySummary: {e}")
            dispatcher.utter_message(
                text="I'm having trouble accessing your mood summary right now. "
                     "Try again later or check your consent settings."
            )
        
        return []


class ActionCrisisRoute(Action):
    """Handle crisis situations with immediate routing."""
    
    def name(self) -> Text:
        return "action_crisis_route"
    
    async def run(
        self, 
        dispatcher: CollectingDispatcher, 
        tracker: Tracker, 
        domain: Dict[Text, Any]
    ) -> List[Dict[Text, Any]]:
        try:
            # Get the last user message
            last_message = tracker.latest_message.get("text", "")
            user_id = tracker.sender_id or "anonymous"
            user_country = tracker.get_slot("user_country") or "default"
            
            # Detect crisis
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{ACTIONS_URL}/crisis",
                    json={
                        "text": last_message,
                        "user_id": user_id
                    },
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    
                    if data["is_crisis"]:
                        # Send crisis message
                        dispatcher.utter_message(text=data["message"])
                        
                        # Send resources
                        if data["resources"]:
                            resource_message = "**Immediate resources:**\n\n"
                            for resource in data["resources"]:
                                if resource.get("number"):
                                    resource_message += f"• {resource['name']}: {resource['number']}\n"
                                if resource.get("url"):
                                    resource_message += f"  {resource['url']}\n"
                            
                            dispatcher.utter_message(text=resource_message)
                        
                        # Add emergency reminder
                        dispatcher.utter_message(
                            text="🚨 **If you're in immediate danger, call emergency services now.** "
                                 "Your safety is the most important thing."
                        )
                    else:
                        dispatcher.utter_message(text=data["message"])
                else:
                    # Fallback crisis message
                    dispatcher.utter_message(
                        text="I'm concerned about what you're sharing. "
                             "Please contact emergency services or a mental health professional immediately. "
                             "Your safety is important."
                    )
        except Exception as e:
            print(f"Error in ActionCrisisRoute: {e}")
            # Always provide crisis resources on error
            dispatcher.utter_message(
                text="I'm concerned about what you're sharing. "
                     "Please contact emergency services or a mental health professional immediately. "
                     "Your safety is important."
            )
        
        return []


class ActionDeleteData(Action):
    """Delete user data (GDPR compliance)."""
    
    def name(self) -> Text:
        return "action_delete_data"
    
    async def run(
        self, 
        dispatcher: CollectingDispatcher, 
        tracker: Tracker, 
        domain: Dict[Text, Any]
    ) -> List[Dict[Text, Any]]:
        try:
            user_id = tracker.sender_id or "anonymous"
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{ACTIONS_URL}/delete",
                    json={"user_id": user_id},
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    dispatcher.utter_message(
                        text="✅ Your data has been deleted successfully. "
                             "Thank you for using the wellbeing check-in bot."
                    )
                else:
                    dispatcher.utter_message(
                        text="I'm having trouble deleting your data right now. "
                             "Please try again later or contact support."
                    )
        except Exception as e:
            print(f"Error in ActionDeleteData: {e}")
            dispatcher.utter_message(
                text="I'm having trouble deleting your data right now. "
                     "Please try again later or contact support."
            )
        
        return []
