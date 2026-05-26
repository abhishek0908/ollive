# LLM SDK

A lightweight, provider-agnostic SDK for interacting with LLM APIs. Built with OpenRouter as the default provider, but designed to be extensible.

## Architecture

```
┌──────────────┐     ┌──────────────────┐     ┌──────────────────┐
│  ChatService │────▶│  LoggingClient   │────▶│  OpenRouter      │
│  (consumer)  │     │  (middleware)    │     │  Provider        │
└──────────────┘     │                  │     │  (OpenAI SDK)    │
                     │  - PII redaction │     └──────────────────┘
                     │  - Logging       │
                     │  - Metrics       │
                     │  - Event bus     │
                     └──────────────────┘
                              │
                              ▼
                     ┌──────────────────┐
                     │  POST /logs      │
                     │  (ingestion API) │
                     └──────────────────┘
```

## Layers

### 1. Provider (`providers/`)

The lowest layer — implements the actual HTTP calls to an LLM API.

**`LLMProvider`** — abstract base class:
- `generate(messages, model, max_tokens)` → `(text, InferenceMeta)`
- `stream(messages, model, max_tokens)` → `AsyncGenerator[str]`
- `close()` — cleanup

**`OpenRouterProvider`** — ships with the SDK. Uses `AsyncOpenAI` under the hood, pointed at `https://openrouter.ai/api/v1`.

**`InferenceMeta`** — metadata returned from every inference:
- `model` — the actual model used
- `latency_ms` — end-to-end latency
- `prompt_tokens` / `completion_tokens` / `total_tokens` — usage
- `ttft_ms` — time to first token (stream only)

### 2. Factory (`providers/factory.py`)

Simple registry pattern:

```python
get_provider("openrouter")          # returns OpenRouterProvider
register_provider("custom", MyProv) # add your own
list_providers()                    # ["openrouter"]
```

### 3. LoggingClient (`logging_client.py`)

Wraps any `LLMProvider` with cross-cutting concerns:

| Feature | What it does |
|---------|-------------|
| **PII Redaction** | Scrubs emails, phones, SSNs, IPs, etc. from prompts before sending |
| **Request/Response Logging** | Sends metadata to the ingestion API (`POST /logs`) after every call |
| **Event Bus** | Emits `inference.completed` / `inference.failed` events for real-time consumers |
| **Correlation ID** | Accepts an optional `correlation_id` (e.g. conversation ID) to trace calls across systems |

Two methods mirror the provider:
- `generate(messages, correlation_id, model)` — non-streaming
- `stream(messages, correlation_id, model)` — streaming (async generator)

Both accept `**kwargs` that pass through to the underlying provider (e.g. `temperature`, `top_p`).

### 4. Event Bus Integration

Events emitted by LoggingClient:

| Event | Payload |
|-------|---------|
| `inference.completed` | `{ correlation_id, provider, model, latency_ms, total_tokens, status }` |
| `inference.failed` | `{ correlation_id, provider, error }` |

## Usage

```python
from app.llm_sdk import LoggingClient, LLMMessage
from app.model.message import MessageRole

# Create a client with model and API key
llm = LoggingClient(api_key="sk-or-v1-...", model="openai/gpt-4o")

# Non-streaming — uses the client's model by default
response = await llm.generate(
    messages=[LLMMessage(role=MessageRole.user, content="Hello")],
    correlation_id="conv-123",
)

# Streaming — override model per-call if needed
async for token in llm.stream(
    messages=[LLMMessage(role=MessageRole.user, content="Write a poem")],
    correlation_id="conv-123",
    model="anthropic/claude-3.5-sonnet",  # optional override
):
    print(token, end="")
```

## Adding a new provider

```python
from app.llm_sdk.providers.base import LLMProvider, InferenceMeta
from app.llm_sdk import register_provider

class MyProvider(LLMProvider):
    provider_name = "my-provider"

    async def generate(self, messages, model="", max_tokens=1024, **kwargs):
        # call your API
        return "response", InferenceMeta(model=model, latency_ms=100)

    async def stream(self, messages, model="", max_tokens=1024, **kwargs):
        # yield tokens
        yield "token"

register_provider("my-provider", MyProvider)
```

## Configuration

| Env var | Default | Description |
|---------|---------|-------------|
| `OPENROUTER_API_KEY` | `""` | OpenRouter API key |
| `INGESTION_URL` | `http://localhost:8000/logs` | Inference log endpoint |
