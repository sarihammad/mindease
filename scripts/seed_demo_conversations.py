#!/usr/bin/env python3
"""Seed demo conversations for testing and development."""

import asyncio
import httpx
import json
from datetime import datetime, timedelta
import random


DEMO_CONVERSATIONS = [
    {
        "user_id": "demo_user_1",
        "conversations": [
            {"message": "hi", "expected_intent": "greet"},
            {"message": "let's do a check in", "expected_intent": "check_in_start"},
            {"message": "I'm feeling anxious about work", "expected_intent": "report_mood_negative"},
            {"message": "help me calm down", "expected_intent": "ask_coping"},
        ]
    },
    {
        "user_id": "demo_user_2", 
        "conversations": [
            {"message": "hello", "expected_intent": "greet"},
            {"message": "mood check", "expected_intent": "check_in_start"},
            {"message": "feeling great today", "expected_intent": "report_mood_positive"},
        ]
    },
    {
        "user_id": "demo_user_3",
        "conversations": [
            {"message": "hey", "expected_intent": "greet"},
            {"message": "can we check in", "expected_intent": "check_in_start"},
            {"message": "really overwhelmed with everything", "expected_intent": "report_mood_negative"},
            {"message": "what can I do", "expected_intent": "ask_coping"},
        ]
    }
]

MOOD_ENTRIES = [
    {"mood_label": "anxious", "intensity": "high", "stressor_type": "work"},
    {"mood_label": "sad", "intensity": "medium", "stressor_type": "relationship"},
    {"mood_label": "stressed", "intensity": "high", "stressor_type": "deadlines"},
    {"mood_label": "happy", "intensity": "medium", "stressor_type": None},
    {"mood_label": "overwhelmed", "intensity": "high", "stressor_type": "life"},
    {"mood_label": "neutral", "intensity": "low", "stressor_type": None},
]


async def test_rasa_endpoint(message: str, sender_id: str) -> dict:
    """Test Rasa endpoint with a message."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "http://localhost:5005/webhooks/rest/webhook",
                json={"sender": sender_id, "message": message},
                timeout=10.0
            )
            return response.json() if response.status_code == 200 else []
    except Exception as e:
        print(f"Error testing Rasa endpoint: {e}")
        return []


async def test_actions_endpoint(endpoint: str, data: dict) -> dict:
    """Test actions endpoint."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"http://localhost:5055{endpoint}",
                json=data,
                timeout=10.0
            )
            return response.json() if response.status_code == 200 else {}
    except Exception as e:
        print(f"Error testing actions endpoint: {e}")
        return {}


async def seed_demo_data():
    """Seed demo data for testing."""
    print("🌱 Seeding demo conversations and data...")
    
    # Test action server health first
    print("Testing action server health...")
    health_data = await test_actions_endpoint("/healthz", {})
    if health_data.get("status") == "ok":
        print("✅ Action server is healthy")
    else:
        print("❌ Action server health check failed")
        return
    
    # Test Rasa server
    print("Testing Rasa server...")
    rasa_responses = await test_rasa_endpoint("hi", "test_user")
    if rasa_responses:
        print("✅ Rasa server is responding")
    else:
        print("❌ Rasa server not responding")
        return
    
    # Run demo conversations
    print("\n📝 Running demo conversations...")
    for demo in DEMO_CONVERSATIONS:
        user_id = demo["user_id"]
        print(f"\n👤 User: {user_id}")
        
        for conv in demo["conversations"]:
            message = conv["message"]
            expected_intent = conv["expected_intent"]
            
            print(f"  💬 Sending: '{message}'")
            responses = await test_rasa_endpoint(message, user_id)
            
            if responses:
                for response in responses:
                    print(f"  🤖 Bot: {response.get('text', 'No text')}")
            else:
                print(f"  ❌ No response for: {message}")
            
            # Small delay between messages
            await asyncio.sleep(1)
    
    # Seed mood log entries
    print("\n📊 Seeding mood log entries...")
    for i, mood_entry in enumerate(MOOD_ENTRIES):
        user_id = f"demo_user_{i % 3 + 1}"
        
        # Add some time variation
        timestamp = datetime.now() - timedelta(days=random.randint(0, 7))
        
        log_data = {
            "user_id": user_id,
            "mood_label": mood_entry["mood_label"],
            "intensity": mood_entry["intensity"],
            "stressor_type": mood_entry["stressor_type"],
            "consent_logging": True
        }
        
        result = await test_actions_endpoint("/log", log_data)
        if result.get("message") == "Mood logged successfully":
            print(f"  ✅ Logged mood for {user_id}: {mood_entry['mood_label']}")
        else:
            print(f"  ❌ Failed to log mood for {user_id}")
    
    # Test weekly summaries
    print("\n📈 Testing weekly summaries...")
    for user_id in ["demo_user_1", "demo_user_2", "demo_user_3"]:
        summary_data = {"user_id": user_id}
        summary = await test_actions_endpoint("/summary/weekly", summary_data)
        
        if summary.get("user_id"):
            print(f"  📊 {user_id}: {summary.get('total_entries', 0)} entries, "
                  f"most common mood: {summary.get('most_common_mood', 'None')}")
        else:
            print(f"  ❌ Failed to get summary for {user_id}")
    
    # Test crisis detection
    print("\n🚨 Testing crisis detection...")
    crisis_tests = [
        "I'm feeling anxious",
        "I want to hurt myself",
        "I'm going to hurt someone"
    ]
    
    for test_message in crisis_tests:
        crisis_data = {"text": test_message, "user_id": "test_user"}
        crisis_result = await test_actions_endpoint("/crisis", crisis_data)
        
        is_crisis = crisis_result.get("is_crisis", False)
        crisis_type = crisis_result.get("crisis_type")
        
        if is_crisis:
            print(f"  🚨 Crisis detected: '{test_message}' -> {crisis_type}")
        else:
            print(f"  ✅ No crisis: '{test_message}'")
    
    print("\n🎉 Demo data seeding completed!")
    print("\nYou can now test the bot with:")
    print("  curl -X POST 'http://localhost:5005/webhooks/rest/webhook' \\")
    print("    -H 'Content-Type: application/json' \\")
    print("    -d '{\"sender\":\"test\",\"message\":\"hi\"}'")


if __name__ == "__main__":
    asyncio.run(seed_demo_data())
