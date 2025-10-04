# Features

- **Multi-Provider Architecture**: Abstract interfaces for chat providers (Telegram implemented)
- **Message Pipeline**: Extensible validators and processors for message handling
- **Command System**: Pluggable command handlers with routing
- **Background Jobs**: Redis Queue (RQ) integration for async task processing
- **Data Persistence**: MongoDB with Beanie ODM for document storage
- **Access Control**: Chat ID whitelisting for security
- **Dependency Injection**: Clean architecture with dependency-injector
- **Structured Logging**: JSON/text logging with loguru
- **Type Safety**: Full type hints with mypy validation
- **Code Quality**: Pre-commit hooks with ruff, mypy

## Architecture

### Core Components

```
app/
├── chat/                      # Domain layer - chat business logic
│   ├── models.py              # Beanie documents (ChatUser, ChatSession, ChatMessage)
│   ├── schemas.py             # Pydantic schemas & DTOs
│   ├── protocols.py           # Abstract interfaces (Protocol classes)
│   ├── services.py            # ChatFacade, ChatProviderRegistry
│   ├── context.py             # ChatContext for message processing
│   ├── constants.py           # Enums (ChatProviderName, ChatMessageRole)
│   ├── exceptions.py          # Domain exceptions
│   └── chat_interactions/     # Message handling layer
│       ├── handlers.py        # IncomingMessageRouter, handlers
│       ├── commands.py        # Command implementations
│       └── validators.py      # Message validators
│
├── infrastructure/            # Infrastructure implementations
│   ├── telegram/              # Telegram provider
│   │   ├── bot/service.py     # TelegramBotService wrapper
│   │   ├── implementation.py  # TelegramChatProviderService
│   │   ├── adapters.py        # Protocol adapters for Telegram
│   │   └── config.py          # Telegram settings
│   ├── mongodb/               # MongoDB implementation
│   │   ├── client.py          # Beanie initialization
│   │   ├── implementation.py  # Storage services
│   │   └── config.py          # MongoDB settings
│   └── redis_queue/           # Background job system
│       ├── service.py         # RQService wrapper
│       ├── tasks.py           # Task definitions
│       └── config.py          # Redis settings
│
├── core/                      # Core utilities
│   └── logging/               # Logging configuration
│       ├── main.py            # setup_logging()
│       └── config.py          # Logging settings
│
├── cli/                       # CLI commands
│   └── telegram/main.py       # Telegram bot CLI (pull, setup_webhook)
│
├── container.py               # DI container setup
├── config.py                  # Base configuration
└── constants.py               # Application constants
```

### Message Flow

1. **Telegram Update** → `TelegramProviderUpdate` (adapter)
2. **Router** → Determines command vs message
3. **Handler** → `IncomingCommandHandler` or `IncomingMessageHandler`
4. **ChatFacade** → Orchestrates storage, validation, processing
5. **Validators** → Check message validity (permissions, format)
6. **Processors** → Transform/enrich message content
7. **Provider Service** → Send response via platform API

## Tech Stack

### Core

- **Python 3.13+** - Latest Python with modern features
- **FastAPI 0.116+** - High-performance async web framework
- **Pydantic 2.x** - Data validation and settings management
- **Dependency Injector 4.48+** - Inversion of control container

### Data & Storage

- **MongoDB** - Document database
- **Beanie 2.0+** - Async ODM for MongoDB
- **Redis** - In-memory data store
- **RQ (Redis Queue) 2.6+** - Background job processing

### Chat Integration

- **python-telegram-bot 22.4+** - Telegram Bot API wrapper
- **httpx 0.28+** - Async HTTP client

### Development

- **pytest** - Testing framework with async support
- **ruff** - Fast Python linter & formatter
- **mypy** - Static type checker
- **pre-commit** - Git hooks for code quality
- **uvicorn** - ASGI server

## Installation

### Prerequisites

- Python 3.13+
- MongoDB (local/remote instance)
- Redis (for background jobs)
- [uv](https://docs.astral.sh/uv/getting-started/installation/) package manager

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd {directory}
   ```

2. **Install dependencies**
   ```bash
   # Local development (includes dev tools)
   ./scripts/init.py local

   # Production (minimal dependencies)
   ./scripts/init.py prod
   ```

3. **Configure environment**

   Create `.env` file in project root:
   ```bash
   # Telegram Bot
   TELEGRAM_BOT_TOKEN=your_bot_token_here
   TELEGRAM_BOT_WEBHOOK_URL=https://yourdomain.com/webhook  # Optional for webhooks
   TELEGRAM_BOT_WEBHOOK_SECRET=your_secret                  # Optional

   # MongoDB
   MONGO_URI=mongodb://localhost:27017

   # Redis Queue
   RQ_REDIS_DSN=redis://localhost:6379/0

   # Access Control
   CHAT_ALLOWED_IDS=123456789,987654321  # Comma-separated Telegram user IDs

   # Logging
   LOGGING_LEVEL=INFO          # DEBUG, INFO, WARNING, ERROR
   LOGGING_FORMAT=text         # text or json
   LOGGING_FILE=               # Optional log file path
   ```

4. **Set up pre-commit hooks**
   ```bash
   pre-commit install
   ```

## Usage

### Running the Telegram Bot

**Polling Mode** (Development)

```bash
python cli.py telegram pull
```

**Webhook Mode** (Production)

```bash
# Setup webhook
python cli.py telegram setup_webhook

# Then deploy with your web server (e.g., Gunicorn)
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app
```

### Development Scripts

```bash
# Run development server (if using FastAPI endpoints)
./scripts/dev.py dev

# Run linting and formatting
./scripts/dev.py lint

# Run tests with coverage
./scripts/dev.py test
```

### Manual Commands

```bash
# Linting
ruff check . --fix
ruff format .

# Type checking
mypy app/

# Testing
pytest
pytest --cov=app --cov-report=html
```

## Configuration

### Environment Variables

| Variable                      | Description                            | Default                     | Required |
|-------------------------------|----------------------------------------|-----------------------------|----------|
| `TELEGRAM_BOT_TOKEN`          | Telegram Bot API token                 | -                           | ✅        |
| `TELEGRAM_BOT_WEBHOOK_URL`    | Webhook URL for production             | -                           | ❌        |
| `TELEGRAM_BOT_WEBHOOK_SECRET` | Webhook secret token                   | -                           | ❌        |
| `URI`                         | MongoDB connection string              | `mongodb://localhost:27017` | ✅        |
| `RQ_REDIS_DSN`                | Redis connection for RQ                | `redis://localhost:6379/0`  | ✅        |
| `CHAT_ALLOWED_IDS`            | Whitelisted chat IDs (comma-separated) | `[]`                        | ✅        |
| `LOGGING_LEVEL`               | Log level (DEBUG/INFO/WARNING/ERROR)   | `INFO`                      | ❌        |
| `LOGGING_FORMAT`              | Log format (text/json)                 | `text`                      | ❌        |
| `LOGGING_FILE`                | Optional log file path                 | -                           | ❌        |

### Dependency Injection

The application uses `dependency-injector` for IoC. Main container in `app/container.py`:

```python
ApplicationContainer()
├── telegram_bot  # TelegramBotService
├── telegram_chat_provider_svc  # TelegramChatProviderService
├── provider_registry  # ChatProviderRegistry
├── user_storage  # MongodbChatUserStorageService
├── session_storage  # MongodbChatUserStorageService
├── msg_storage  # MongodbChatUserStorageService
└── chat_facade  # ChatFacade (main orchestrator)
```

## Data Models

### ChatUser

Full user document storing cross-platform identities.

**Fields:**

- `provider_identities: list[ProviderIdentity]` - All platform accounts
- `provider_lookup: dict` - Fast provider→ID mapping
- `primary_username: str | None` - Main username
- `is_active: bool` - Account status
- `created_at`, `updated_at: datetime`

**Methods:**

- `add_provider_identity(identity)` - Link new platform
- `get_provider_identity(provider_name)` - Get platform identity
- `to_embedded(provider_name)` - Create embedded user data

### ChatSession

Platform-specific chat session.

**Fields:**

- `provider: ChatProviderName` - Platform (telegram, etc.)
- `external_chat_id: str` - Platform's chat ID
- `user: ChatUserEmbedded` - Denormalized user data
- `user_ref: Link[ChatUser]` - Reference to full user
- `last_message_at: datetime | None`
- `is_active: bool`

**Methods:**

- `refresh_user_data()` - Sync embedded user from source

### ChatMessage

Individual chat message.

**Fields:**

- `chat_id: PydanticObjectId` - Session reference
- `content: str` - Message text
- `user: ChatUserEmbedded` - Denormalized user
- `role: ChatMessageRole` - USER/ASSISTANT/SYSTEM
- `provider_identity: ChatMessageProviderIdentity` - Platform info

**Methods:**

- `to_sendable()` - Convert to ChatMessageSend DTO

## Extending the System

### Adding a New Chat Provider

1. **Create provider implementation** (`app/infrastructure/your_provider/`)
   ```python
   class YourProviderService(ChatProviderServiceProtocol):
       async def parse_webhook(self, payload: dict) -> ChatProviderWebhookProtocol:
           # Parse provider's webhook payload

       async def send_message(self, msg: ChatMessageSend) -> ChatMessageSend:
           # Send message via provider API
   ```

2. **Create adapters** (`adapters.py`)
   ```python
   class YourProviderUpdate(ChatProviderUpdateProtocol):
       # Implement protocol methods

   class YourProviderWebhookAdapter(ChatProviderWebhookProtocol):
       # Implement webhook parsing
   ```

3. **Register in container** (`app/container.py`)
   ```python
   your_provider_svc = providers.Singleton(YourProviderService, ...)

   provider_registry = providers.Singleton(
       ChatProviderRegistry,
       providers={
           ChatProviderName.TELEGRAM: telegram_chat_provider_svc,
           ChatProviderName.YOUR_PROVIDER: your_provider_svc,
       }
   )
   ```

4. **Add provider enum** (`app/chat/constants.py`)
   ```python
   class ChatProviderName(str, Enum):
       TELEGRAM = "telegram"
       YOUR_PROVIDER = "your_provider"
   ```

### Adding Message Processors

1. **Create processor** (`app/chat/processors/`)
   ```python
   class MyProcessor(ChatMessageProcessorProtocol):
       async def process(self, ctx: ChatContext) -> ChatContext:
           # Transform context, add data, etc.
           ctx.send_msg = ChatMessageSend(...)
           return ctx
   ```

2. **Register in container**
   ```python
   chat_facade = providers.Singleton(
       ChatFacade,
       msg_processors=[my_processor],
       ...
   )
   ```

### Adding Commands

1. **Create command** (`app/chat/chat_interactions/commands.py`)
   ```python
   class MyCommand(IncomingCommand):
       @property
       def name(self) -> str:
           return "mycommand"

       async def execute(self, update: ChatProviderUpdateProtocol):
           # Handle command logic
   ```

2. **Register in handler**
   ```python
   registry = IncomingCommandRegistry(
       commands={
           "hello": HelloIncomingCommand(),
           "mycommand": MyCommand(),
       }
   )
   ```

### Adding Message Validators

1. **Create validator** (`app/chat/chat_interactions/validators.py`)
   ```python
   class MyValidator(ChatMessageValidatorProtocol):
       async def validate(self, ctx: ChatContext) -> ChatMessageValidationResult:
           if not_valid:
               return ChatMessageValidationResult(
                   is_valid=False,
                   validation_message="Error message"
               )
           return ChatMessageValidationResult(is_valid=True, validation_message=None)
   ```

2. **Register in container**
   ```python
   chat_facade = providers.Singleton(
       ChatFacade,
       msg_validators=[my_validator],
       ...
   )
   ```

## Background Jobs

The system uses Redis Queue for background task processing.

**Enqueue a job:**

```python
from app.infrastructure.redis_queue.service import RQService

rq_service = RQService()
job = await rq_service.enqueue(my_task_function, arg1, arg2, kwarg=value)
```

**Check job status:**

```python
job_info = await rq_service.get_job_status(job["id"])
print(job_info["status"])  # QUEUED, STARTED, FINISHED, FAILED
```

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html --cov-report=term-missing

# Run specific test file
pytest app/chat/tests/test_services.py

# Run with verbose output
pytest -v
```

## Code Quality

### Pre-commit Hooks

Automatically runs on `git commit`:

- **ruff** - Linting with auto-fix
- **ruff-format** - Code formatting
- **mypy** - Type checking
- **trailing-whitespace** - Remove trailing whitespace
- **end-of-file-fixer** - Ensure newline at EOF
- **check-yaml** - Validate YAML files
- **check-added-large-files** - Prevent large files

### Manual Quality Checks

```bash
# Linting
ruff check . --fix

# Formatting
ruff format .

# Type checking
mypy app/

# All checks
./scripts/dev.py lint
```

## Project Structure Principles

1. **Clean Architecture**: Domain logic isolated from infrastructure
2. **Protocol-Oriented**: Abstract interfaces for extensibility
3. **Dependency Injection**: Loose coupling via DI container
4. **Provider Agnostic**: Chat providers are pluggable adapters
5. **Type Safe**: Full type hints with mypy validation
6. **Async First**: Built on async/await for performance

## API Documentation

When running with FastAPI endpoints enabled:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Deployment

### Docker (Coming Soon)

```bash
docker-compose up
```

### Production Checklist

- [ ] Set `LOGGING_FORMAT=json` for structured logging
- [ ] Configure `TELEGRAM_BOT_WEBHOOK_URL` and `TELEGRAM_BOT_WEBHOOK_SECRET`
- [ ] Use production MongoDB instance
- [ ] Set up Redis with persistence
- [ ] Configure reverse proxy (nginx/traefik)
- [ ] Set up SSL certificates
- [ ] Enable monitoring (Prometheus/Grafana)
- [ ] Configure log aggregation (ELK/Loki)
- [ ] Set up alerting
- [ ] Review and restrict `CHAT_ALLOWED_IDS`

### Environment-Specific Settings

```bash
# Development
LOGGING_LEVEL=DEBUG
LOGGING_FORMAT=text

# Staging
LOGGING_LEVEL=INFO
LOGGING_FORMAT=json

# Production
LOGGING_LEVEL=WARNING
LOGGING_FORMAT=json
LOGGING_FILE=/var/log/project/app.log
```

## Troubleshooting

### Common Issues

**MongoDB Connection Errors**

```bash
# Check MongoDB is running
mongosh --eval 'db.runCommand({ ping: 1 })'

# Verify MONGO_URI in .env
echo $MONGO_URI
```

**Redis Connection Errors**

```bash
# Check Redis is running
redis-cli ping

# Verify RQ_REDIS_DSN in .env
echo $RQ_REDIS_DSN
```

**Telegram Bot Not Responding**

1. Verify `TELEGRAM_BOT_TOKEN` is correct
2. Check bot is added to allowed chats (`CHAT_ALLOWED_IDS`)
3. Ensure MongoDB and Redis are running
4. Check logs for errors: `LOGGING_LEVEL=DEBUG`

**Import Errors**

```bash
# Reinstall dependencies
./scripts/init.py local

# Check Python version
python --version  # Should be 3.13+
```

## Performance Considerations

- **MongoDB Indexes**: Pre-configured on `ChatUser`, `ChatSession`, `ChatMessage`
- **Connection Pooling**: MongoDB client uses default pooling
- **Async I/O**: All DB/network operations are async
- **Background Jobs**: CPU-intensive tasks should use RQ
- **Denormalization**: User data embedded in sessions for read performance

## Security

- **Access Control**: Whitelist via `CHAT_ALLOWED_IDS`
- **Webhook Security**: Use `TELEGRAM_BOT_WEBHOOK_SECRET` in production
- **Environment Variables**: Never commit `.env` to version control
- **Input Validation**: Pydantic schemas validate all inputs
- **Type Safety**: Mypy catches type-related bugs

## License

[Add your license here]

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

### Development Workflow

1. Install pre-commit hooks: `pre-commit install`
2. Make changes
3. Run tests: `pytest`
4. Run linting: `./scripts/dev.py lint`
5. Commit (pre-commit hooks will run automatically)

## Support

For issues, questions, or contributions:

- Open an issue on GitHub
- Check existing documentation
- Review code examples in `app/`

## Roadmap

- [ ] Discord provider integration
- [ ] Slack provider integration
- [ ] AI message processors (OpenAI, Anthropic)
- [ ] Message history search
- [ ] Analytics dashboard
- [ ] Rate limiting
- [ ] Multi-language support
- [ ] Docker compose for local development
- [ ] Kubernetes deployment manifests
- [ ] CI/CD pipeline templates

---

**Built with ❤️ using FastAPI, MongoDB, and modern Python**
