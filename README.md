# MindEase

A mental health check-ins chatbot that provides daily mood check-ins, empathetic reflections, and brief coping strategies with robust crisis routing.

## Safety Disclaimer

**This bot is not a substitute for professional mental health care.** If you're experiencing a mental health crisis, please contact your local emergency services or crisis hotline immediately. This tool is designed for general wellbeing support and should not be used for diagnostic purposes.

## Features

- **Daily Mood Check-ins**: Quick, non-intrusive mood assessments
- **Empathetic Reflections**: Supportive responses to emotional sharing
- **Coping Micro-exercises**: Evidence-based, brief coping strategies
- **Gratitude Mini-journal**: Simple gratitude practice prompts
- **Sleep & Energy Tips**: Basic wellness guidance
- **Weekly Summary**: Optional mood trend insights
- **Crisis Routing**: Immediate connection to local mental health resources
- **Privacy-First**: Data minimization with opt-in logging and easy data deletion

## Architecture

```mermaid
graph TB
    A[User] --> B[Rasa NLU/Core]
    B --> C[FastAPI Action Server]
    C --> D[SQLite Database]
    C --> E[Crisis Resources]
    C --> F[Coping Library]

    B --> G[DIET Classifier]
    B --> H[Sentence Embeddings]

    C --> I[Logging Store]
    C --> J[Crisis Detection]
    C --> K[Strategy Selection]
```

## Quickstart

### Prerequisites

- Python 3.10+
- Docker (optional)

### Local Development

1. **Setup environment:**

   ```bash
   python -m venv .venv && source .venv/bin/activate
   pip install -r actions/requirements.txt && pip install -r rasa/requirements.txt
   cp env.example .env
   ```

2. **Train the model:**

   ```bash
   make train
   ```

3. **Run tests:**

   ```bash
   make test
   ```

4. **Start services:**

   ```bash
   # Terminal 1: Action server
   make run-actions

   # Terminal 2: Rasa server
   make run-actions
   ```

5. **Test the bot:**
   ```bash
   curl -s http://localhost:5055/healthz
   curl -s http://localhost:5005/status
   curl -s -X POST "http://localhost:5005/webhooks/rest/webhook" \
     -H "Content-Type: application/json" \
     -d '{"sender":"test","message":"hi"}' | jq
   ```

### Docker Deployment

```bash
make compose-up
```

## Privacy & Data Minimization

- **No logging by default**: Users must explicitly opt-in to mood logging
- **Data deletion**: Users can request complete data removal via `/delete_my_data`
- **Minimal storage**: Only essential data is stored when consent is given
- **Local processing**: All NLP processing happens locally

## Testing

```bash
# Run all tests
make test

# Lint and format
make lint
make format

# Unit tests only
pytest tests/
```
For technical issues, please check the troubleshooting section in the documentation. For mental health support, please contact your local mental health services or crisis hotline.
