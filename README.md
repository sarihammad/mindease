# Wellbeing Check-in Bot

A privacy-first mental health check-ins chatbot that provides daily mood check-ins, empathetic reflections, and brief coping strategies with robust crisis routing.

## ⚠️ Safety Disclaimer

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

## Configuration

### Environment Variables

| Variable               | Default                                  | Description                   |
| ---------------------- | ---------------------------------------- | ----------------------------- |
| `RASA_PORT`            | 5005                                     | Rasa server port              |
| `ACTIONS_PORT`         | 5055                                     | Action server port            |
| `ENV`                  | dev                                      | Environment (dev/prod)        |
| `LOG_LEVEL`            | INFO                                     | Logging level                 |
| `DB_URL`               | sqlite:///./data/moodlogs.sqlite         | Database connection           |
| `ALLOW_LOGGING`        | false                                    | Enable mood logging           |
| `EMBEDDING_MODEL`      | sentence-transformers/all-MiniLM-L6-v2   | Embedding model               |
| `CRISIS_RESOURCE_FILE` | ./resources/crisis_resources.sample.json | Crisis resources              |
| `TELEGRAM_BOT_TOKEN`   |                                          | Telegram bot token (optional) |
| `DISABLE_TELEGRAM`     | true                                     | Disable Telegram integration  |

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

## Deployment

### Cloud Platforms

The bot can be deployed on:

- **Render**: Use the provided Dockerfiles
- **Railway**: Deploy with docker-compose
- **Google Cloud Run**: Containerized deployment
- **AWS ECS**: Multi-container setup

### Production Considerations

1. **Environment**: Set `ENV=prod` and appropriate `LOG_LEVEL`
2. **Database**: Use PostgreSQL for production (update `DB_URL`)
3. **Resources**: Verify and localize crisis resources for your region
4. **Monitoring**: Add health checks and logging
5. **Security**: Use HTTPS and secure environment variables

## Ethics & Safety

### Non-Diagnostic Approach

- Avoids clinical labels and diagnostic language
- Focuses on coping strategies and resource connection
- Emphasizes professional care for serious concerns

### Crisis Management

- Immediate routing to emergency services for self-harm/harm-others
- Country-aware resource lookup
- Clear escalation policies

### Resource Sourcing

- Crisis resources are sample data only
- Maintainers must verify and localize for their region
- Regular updates recommended

## Development

### Project Structure

```
mindease/
├── rasa/                 # Rasa NLU/Core configuration
├── actions/              # FastAPI action server
├── docker/               # Docker configuration
├── resources/            # Crisis resources and disclaimers
├── tests/                # Test files
├── scripts/              # Utility scripts
└── .github/workflows/    # CI/CD
```

### Contributing

1. Follow the existing code style (Black + Ruff)
2. Add tests for new features
3. Update documentation for API changes
4. Ensure crisis detection remains robust

## License

This project is designed for educational and supportive purposes. Please ensure compliance with local regulations regarding mental health services and data protection.

## Support

For technical issues, please check the troubleshooting section in the documentation. For mental health support, please contact your local mental health services or crisis hotline.
