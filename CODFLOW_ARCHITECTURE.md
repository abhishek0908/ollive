# CodFlow Architecture — Complete Reference

> **Ollive AI** is a full-stack AI chat platform with real-time streaming, conversation management, and comprehensive observability. It follows the **CodFlow Architecture** — a layered, event-driven design pattern optimized for scalable AI applications.

---

## Table of Contents

1. [System Overview](#1-system-overview)
2. [Architecture Diagram](#2-architecture-diagram)
3. [Layer Breakdown](#3-layer-breakdown)
    - 3.1 [API Layer](#31-api-layer)
    - 3.2 [Service Layer](#32-service-layer)
    - 3.3 [Repository Layer](#33-repository-layer)
    - 3.4 [Database Layer](#34-database-layer)
    - 3.5 [LLM SDK Layer](#35-llm-sdk-layer)
    - 3.6 [Core/Shared Layer](#36-corshared-layer)
    - 3.7 [Frontend Layer](#37-frontend-layer)
4. [Data Flows](#4-data-flows)
    - 4.1 [Chat Lifecycle (WebSocket Streaming)](#41-chat-lifecycle-websocket-streaming)
    - 4.2 [Conversation CRUD Lifecycle](#42-conversation-crud-lifecycle)
    - 4.3 [Metrics & Observability Lifecycle](#43-metrics--observability-lifecycle)
    - 4.4 [Inference Logging Lifecycle](#44-inference-logging-lifecycle)
5. [Database Schema](#5-database-schema)
6. [API Contract](#6-api-contract)
7. [Frontend Component Tree](#7-frontend-component-tree)
8. [Deployment Architecture](#8-deployment-architecture)
9. [Dependency Injection Wiring](#9-dependency-injection-wiring)
10. [Security & Compliance](#10-security--compliance)
11. [Configuration Reference](#11-configuration-reference)
12. [Key Design Decisions](#12-key-design-decisions)

---

## 1. System Overview

Ollive AI is built as a **strictly layered monolith** with clear separation of concerns:

| Aspect | Implementation |
|--------|---------------|
| **Backend** | Python 3.10+, FastAPI, SQLModel, PostgreSQL 16 |
| **Frontend** | React 19, Vite 8, Tailwind CSS 4, React Router 7 |
| **LLM Integration** | Pluggable provider system (OpenRouter via AsyncOpenAI) |
| **Observability** | Structured logging (structlog), inference metrics ingestion |
| **Infrastructure** | Docker, Kubernetes-ready, nginx reverse proxy |

### Core Principles

| Principle | How |
|-----------|-----|
| **Layered Decoupling** | API → Service → Repository → Database (talks only to neighbor) |
| **Dependency Injection** | All wired via FastAPI `Depends()` in `deps.py` |
| **Observability First** | Every LLM call logged with correlation IDs |
| **Model Agnostic** | Provider factory swaps backends without code changes |
| **Async Streaming** | WebSocket-based token-by-token streaming to UI |

---

## 2. Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          CLIENT (Browser / React SPA)                          │
│                                                                                 │
│   ┌──────────────┐  ┌──────────────────┐  ┌─────────────────────────────────┐  │
│   │  App.jsx      │  │  Chat.jsx        │  │  Dashboard.jsx                 │  │
│   │  (Layout +    │  │  (WebSocket +    │  │  (REST /metrics +              │  │
│   │   Sidebar)    │  │   Conversation   │  │   Charts + Tables)             │  │
│   └──────────────┘  │   Sidebar)        │  └─────────────────────────────────┘  │
│                      └──────────────────┘                                      │
└──────────────────────────┬──────────────────────────────────────────────────────┘
                           │
              ┌────────────┴────────────┐
              │ HTTP REST (JSON)         │ WebSocket (streaming)
              │ :8080 → nginx → backend  │ ws://host/ws/chat/{conv_id}
              └────────────┬────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────────────────────┐
│                           API LAYER (FastAPI Routers)                          │
│                                                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐    │
│  │ health.py    │  │ chat.py      │  │ ingestion.py │  │ metrics.py       │    │
│  │ GET /health  │  │ POST /conv   │  │ POST /logs   │  │ GET /metrics     │    │
│  │              │  │ GET /conv    │  │ GET /logs    │  │                  │    │
│  │              │  │ DELETE /conv │  │              │  │                  │    │
│  │              │  │ GET msgs     │  │              │  │                  │    │
│  │              │  │ WS /ws/chat  │  │              │  │                  │    │
│  └──────────────┘  └──────┬───────┘  └──────┬───────┘  └────────┬─────────┘    │
└───────────────────────────┼─────────────────┼───────────────────┼──────────────┘
                            │                 │                   │
                            ▼                 ▼                   ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          SERVICE LAYER (Business Logic)                        │
│                                                                                 │
│  ┌────────────────────┐  ┌────────────────────┐  ┌────────────────────────┐    │
│  │ ChatService        │  │ ConversationService │  │ MetricsService         │    │
│  │  - build_context   │  │  - create           │  │  - summary()           │    │
│  │  - process_chat    │  │  - list             │  │  - timeline()          │    │
│  │  - process_stream  │  │  - delete           │  │  - models()            │    │
│  │  - get_history     │  │  - verify_ownership │  │  - get_all()           │    │
│  └────────┬───────────┘  │  - touch            │  └────────────────────────┘    │
│           │              └────────────────────┘                                 │
│           │              ┌────────────────────┐                                 │
│           └─────────────►│ IngestionService   │                                 │
│                          │  - process_log     │                                 │
│                          │  - get_logs        │                                 │
│                          └────────────────────┘                                 │
└───────────────────────────┬─────────────────┬───────────────────┬──────────────┘
                            │                 │                   │
                            ▼                 ▼                   ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                       REPOSITORY LAYER (Data Access)                           │
│                                                                                 │
│  ┌────────────────────┐  ┌────────────────────┐  ┌────────────────────────┐    │
│  │ ChatRepository     │  │ ConversationRepo   │  │ MetricsRepository      │    │
│  │  - create_message  │  │  - create          │  │  - get_logs_since      │    │
│  │  - get_messages    │  │  - get             │  │  - count_total_since   │    │
│  │  - get_all_messages│  │  - list            │  │  - count_errors_since  │    │
│  └────────────────────┘  │  - update_title    │  └────────────────────────┘    │
│                          │  - touch           │  ┌────────────────────────┐    │
│                          │  - delete          │  │ IngestionRepository    │    │
│                          └────────────────────┘  │  - create_log          │    │
│                                                  │  - get_logs            │    │
│                                                  └────────────────────────┘    │
└───────────────────────────┬────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                        DATABASE LAYER (PostgreSQL 16)                          │
│                                                                                 │
│  ┌──────────────────────┐  ┌──────────────────────┐  ┌──────────────────────┐  │
│  │ conversations        │  │ messages              │  │ inference_logs       │  │
│  │ id (UUID, PK)        │◄┤│ id (UUID, PK)         │  │ id (UUID, PK)        │  │
│  │ session_id (idx)     │  ││ conversation_id (FK)  │  │ correlation_id (idx) │  │
│  │ title                │  ││ role (user/asst/sys)  │  │ provider             │  │
│  │ created_at           │  ││ content               │  │ model                │  │
│  │ updated_at           │  ││ created_at            │  │ latency_ms           │  │
│  └──────────────────────┘  └──────────────────────┘  │ prompt_tokens         │  │
│                                                        │ completion_tokens     │  │
│                                                        │ total_tokens          │  │
│                                                        │ status                │  │
│                                                        │ error_message         │  │
│                                                        │ created_at            │  │
│                                                        └──────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────┐
│                         LLM SDK (Cross-Cutting Layer)                          │
│                                                                                 │
│   ┌─────────────────────────────────────────────────────────────────────────┐  │
│   │  LoggingClient (Decorator/Middleware Pattern)                           │  │
│   │   - PII redaction (before sending to LLM)                              │  │
│   │   - Correlation ID injection                                           │  │
│   │   - Async inference logging (fire-and-forget POST /logs)               │  │
│   │   - Error handling & status tracking                                   │  │
│   └──────────────────────────┬──────────────────────────────────────────────┘  │
│                              │                                                  │
│   ┌──────────────────────────▼──────────────────────────────────────────────┐  │
│   │  Provider Factory (Registry Pattern)                                   │  │
│   │   - register_provider(name, class)                                     │  │
│   │   - get_provider(name, **kwargs)                                       │  │
│   │   - list_providers()                                                   │  │
│   │   Registry: "openrouter" → OpenRouterProvider                          │  │
│   └──────────────────────────┬──────────────────────────────────────────────┘  │
│                              │                                                  │
│   ┌──────────────────────────▼──────────────────────────────────────────────┐  │
│   │  OpenRouterProvider (LLMProvider ABC)                                  │  │
│   │   - AsyncOpenAI client with OpenRouter base URL                        │  │
│   │   - generate() → tuple[str, InferenceMeta]                             │  │
│   │   - stream() → AsyncGenerator[str, None]                               │  │
│   │   - Tracks: latency, TTFT, token usage, model name                      │  │
│   └─────────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Layer Breakdown

### 3.1 API Layer

**Location**: `backend/app/api/` — Params in, JSON out. No business logic.

| File | Endpoints | Role |
|------|-----------|------|
| `health.py` | `GET /health` | Liveness probe |
| `chat.py` | `POST/GET/DELETE /conversations`, `GET .../messages`, `WS /ws/chat/{id}` | Chat CRUD + streaming |
| `ingestion.py` | `POST/GET /logs` | Inference log ingestion |
| `metrics.py` | `GET /metrics` | Dashboard aggregations |

All responses use: `{success, message, data, error_code}`

### 3.2 Service Layer

**Location**: `backend/app/services/` — Orchestrates business logic. Receives repos + LLM via DI.

| Service | Methods | Role |
|---------|---------|------|
| `ChatService` | `_build_context`, `process_chat`, `process_chat_stream`, `get_history` | Saves messages, calls LLM, returns tokens |
| `ConversationService` | `create`, `get`, `list`, `delete`, `verify_ownership`, `touch` | Conversation lifecycle + session guard |
| `IngestionService` | `process_log`, `get_logs` | Validates + stores inference logs |
| `MetricsService` | `summary`, `timeline`, `models`, `get_all` | Aggregates dashboard stats from `inference_logs` |

### 3.3 Repository Layer

**Location**: `backend/app/repositories/`

Pure data access — no business logic. Each repository wraps SQLModel queries for its entity.

| Repository | Methods | SQL Features |
|------------|---------|--------------|
| `ChatRepository` | `create_message`, `get_messages` (last N), `get_all_messages` (paginated) | Ordered DESC, reversed for ASC |
| `ConversationRepository` | `create`, `get`, `list` (by session_id), `update_title`, `touch`, `delete` | Cascade delete via Relationship |
| `IngestionRepository` | `create_log` (from dict), `get_logs` (by correlation_id) | Dynamic WHERE |
| `MetricsRepository` | `get_logs_since`, `get_logs_since_desc`, `count_total_since`, `count_errors_since` | `func.count()`, time-range filtering |

### 3.4 Database Layer

**Location**: `backend/app/db/database.py`

| Aspect | Detail |
|--------|--------|
| **ORM** | SQLModel (SQLAlchemy + Pydantic) |
| **Migrations** | Auto `create_all()` on startup + inline ALTER for schema changes |
| **Tables** | `conversations`, `messages`, `inference_logs` |

### 3.5 LLM SDK Layer

**Location**: `backend/app/llm_sdk/` — Self-contained, provider-agnostic LLM integration.

```
Service → LoggingClient (PII, logging, correlation ID)
              → Provider Factory (registry pattern)
                  → OpenRouterProvider (AsyncOpenAI SDK)
```

| Layer | File | Role |
|-------|------|------|
| **1. Abstract Provider** | `providers/base.py` | `LLMProvider` ABC: `generate()`, `stream()`, `close()` |
| **2. Factory** | `providers/factory.py` | Registry: `register_provider()`, `get_provider()`, `list_providers()` |
| **3. OpenRouter** | `providers/openrouter.py` | `AsyncOpenAI` → `openrouter.ai/api/v1`; tracks latency, TTFT, tokens |
| **4. LoggingClient** | `logging_client.py` | Wraps provider: PII redaction, correlation IDs, fire-and-forget `POST /logs` |

### 3.6 Core/Shared Layer

**Location**: `backend/app/core/`

| File | Purpose |
|------|---------|
| `config.py` | `Settings` via `pydantic-settings` (reads `.env`) |
| `logger.py` | `structlog` — ISO timestamps, JSON prod, colored dev |
| `exceptions.py` | `AppException(message, status_code, error_code)` |
| `exception_handler.py` | `AppException` → structured JSON; generic → 500 |
| `response_format.py` | `ApiResponse(success, message, data, error_code)` |
| `pii.py` | Regex PII redaction (email, phone, SSN, card, IP, Aadhaar, PAN, passport, name, address) |

PII patterns — see [Section 10](#10-security--compliance).

### 3.7 Frontend Layer

**Location**: `frontend/src/`

Built with React 19, Vite 8, Tailwind CSS 4, and React Router 7.

| File | Purpose |
|------|---------|
| `main.jsx` | Entry point, mounts `<BrowserRouter>` |
| `App.jsx` | Layout with fixed sidebar navigation, routes for `/chat` and `/dashboard` |
| `Chat.jsx` | Full chat UI: WebSocket streaming, conversation sidebar, markdown rendering, message bubbles, auto-textarea |
| `Dashboard.jsx` | Metrics dashboard: summary cards, bar charts, sparklines, model table |
| `session.js` | Session ID management via `localStorage` + `crypto.randomUUID()` |
| `index.css` | Tailwind imports + custom prose/scrollbar styles |

**Key frontend decisions**:

| Decision | Approach |
|----------|----------|
| **State management** | React hooks only (`useState`, `useRef`, `useCallback`) — no Redux/Zustand |
| **Conversations** | `useConversations()` hook — REST CRUD with auto-refresh |
| **Chat streaming** | `useChat(convId)` hook — WebSocket lifecycle, message buffer, streaming state |
| **Reconnection** | New WS on `convId` change via `useEffect` cleanup |
| **Auto-scroll** | `useRef` + `scrollIntoView` on new messages |
| **Session** | `crypto.randomUUID()` in localStorage, sent as `X-Session-ID` header |

---

## 4. Data Flows

### 4.1 Chat Lifecycle (WebSocket Streaming)

```
USER                   FRONTEND                         BACKEND                         LLM (OpenRouter)
 │                        │                                │                                │
 │   Types message        │                                │                                │
 │───────────────────────>│                                │                                │
 │                        │  1. WS Connect (on mount)      │                                │
 │                        │  ws://host/ws/chat/{conv_id}   │                                │
 │                        │  ?session_id={sid}             │                                │
 │                        │───────────────────────────────>│                                │
 │                        │                                │  2. verify_ownership()          │
 │                        │                                │  Checks conv.session_id == sid  │
 │                        │                                │  Fails → close(4003)            │
 │                        │                                │                                │
 │                        │  3. WS: Send text message      │                                │
 │                        │───────────────────────────────>│                                │
 │                        │                                │  4. ChatService._build_context │
 │                        │                                │     a. Save user msg to DB     │
 │                        │                                │     b. Fetch last 6 messages   │
 │                        │                                │     c. Build LLMMessage[]       │
 │                        │                                │     d. Prepend system prompt   │
 │                        │                                │                                │
 │                        │                                │  5. LoggingClient.stream()      │
 │                        │                                │     a. PII redact messages      │
 │                        │                                │     b. Call provider.stream()   │
 │                        │                                │───────────────────────────────>│
 │                        │                                │                                │
 │                        │                                │  <─── token chunks ────────────│
 │                        │  6. WS: Send token             │                                │
 │                        │<───────────────────────────────│                                │
 │                        │                                │                                │
 │  7. See rendered       │                                │                                │
 │  markdown tokens       │                                │                                │
 │<───────────────────────│                                │                                │
 │                        │                                │  8. Stream complete              │
 │                        │                                │     a. Save full assistant msg  │
 │                        │                                │     b. conversation.touch()      │
 │                        │                                │     c. _log() → POST /logs      │
 │                        │                                │       (fire-and-forget)          │
 │                        │                                │───────────────────────────────>│
 │                        │                                │                                │
 │                        │                                │  9. IngestionService           │
 │                        │                                │     process_log() → store       │
 │                        │                                │     InferenceLog in DB           │
```

### 4.2 Conversation CRUD Lifecycle

```
FRONTEND (REST)          BACKEND API                      SERVICE                          DB
 │                        │                                │                                │
 │  POST /conversations   │                                │                                │
 │  X-Session-ID: {sid}  │                                │                                │
 │───────────────────────>│                                │                                │
 │                        │  ConversationService.create()  │                                │
 │                        │───────────────────────────────>│                                │
 │                        │                                │  ConversationRepo.create()      │
 │                        │                                │───────────────────────────────>│
 │                        │                                │<─── Conversation(id, title...)─│
 │                        │<─────── ConversationResponse───│                                │
 │<── ApiResponse(data=───│                                │                                │
 │    ConversationResponse)│                                │                                │
 │                        │                                │                                │
 │  GET /conversations    │                                │                                │
 │───────────────────────>│                                │                                │
 │                        │  ConversationService.list()    │                                │
 │                        │───────────────────────────────>│                                │
 │                        │                                │  ConversationRepo.list(sid)     │
 │                        │                                │───────────────────────────────>│
 │                        │                                │<─── Conversation[]              │
 │                        │<─── ConversationListItem[]─────│                                │
 │<── ApiResponse(data=───│                                │                                │
 │    ConversationListItem)│                                │                                │
 │                        │                                │                                │
 │  DELETE /conv/{id}     │                                │                                │
 │───────────────────────>│                                │                                │
 │                        │  ConversationService.delete()  │                                │
 │                        │───────────────────────────────>│                                │
 │                        │                                │  ConversationRepo.delete(id)    │
 │                        │                                │───────────────────────────────>│
 │                        │                                │  (cascade deletes messages)     │
 │                        │<─────── success ───────────────│                                │
 │<── ApiResponse(success)│                                │                                │
```

### 4.3 Metrics & Observability Lifecycle

```
FRONTEND (Dashboard)      BACKEND API                      SERVICE                         DB
 │                        │                                │                                │
 │  GET /metrics?hours=24 │                                │                                │
 │───────────────────────>│                                │                                │
 │                        │  MetricsService.get_all(24)    │                                │
 │                        │───────────────────────────────>│                                │
 │                        │                                │  MetricsRepo.count_total_since  │
 │                        │                                │───────────────────────────────>│
 │                        │                                │<─── int                        │
 │                        │                                │                                │
 │                        │                                │  MetricsRepo.count_errors_since │
 │                        │                                │───────────────────────────────>│
 │                        │                                │<─── int                        │
 │                        │                                │                                │
 │                        │                                │  MetricsRepo.get_logs_since     │
 │                        │                                │───────────────────────────────>│
 │                        │                                │<─── InferenceLog[]             │
 │                        │                                │                                │
 │                        │  Returns:                      │                                │
 │                        │  summary: {                    │                                │
 │                        │    total_requests,             │                                │
 │                        │    error_count/rate,           │                                │
 │                        │    avg/max/p95 latency,        │                                │
 │                        │    avg/total tokens,           │                                │
 │                        │    throughput_rph,             │                                │
 │                        │    success_rate,               │                                │
 │                        │    latency_per_token_ms        │                                │
 │                        │  }                             │                                │
 │                        │  timeline: [{time, requests,   │                                │
 │                        │    errors, avg_latency,        │                                │
 │                        │    total_tokens}]              │                                │
 │                        │  models: [{model, requests,    │                                │
 │                        │    errors, avg_latency,        │                                │
 │                        │    total_tokens}]              │                                │
 │<── ApiResponse(data=───│                                │                                │
 │    MetricsResponse)     │                                │                                │
```

### 4.4 Inference Logging Lifecycle

```
LoggingClient (after stream completes)
 │
 │  POST /logs (fire-and-forget via httpx.AsyncClient)
 │  {
 │    "correlation_id": "conv-uuid",
 │    "provider": "openrouter",
 │    "model": "openai/gpt-4o",
 │    "latency_ms": 1234.56,
 │    "prompt_tokens": 150,
 │    "completion_tokens": 200,
 │    "total_tokens": 350,
 │    "request_preview": "user: ... system: ...",
 │    "response_preview": "Here is...",
 │    "status": "success",
 │    "error_message": null
 │  }
 │
 ▼
IngestionService.process_log()
 │
 ▼
IngestionRepository.create_log(data)
 │
 ▼
inference_logs table
```

Note: The ingestion call is fire-and-forget. If the POST fails, the warning is logged but the chat response is still delivered to the user.

---

## 5. Database Schema

### Table: `conversations`

```sql
CREATE TABLE conversations (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id  VARCHAR(64) NOT NULL DEFAULT '' INDEX,
    title       VARCHAR(200),
    created_at  TIMESTAMP NOT NULL DEFAULT now(),
    updated_at  TIMESTAMP NOT NULL DEFAULT now()
);

-- Relationships: messages (1:N)
```

### Table: `messages`

```sql
CREATE TABLE messages (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role            VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content         TEXT NOT NULL,
    created_at      TIMESTAMP NOT NULL DEFAULT now()
);

CREATE INDEX idx_messages_conversation_id ON messages(conversation_id);
```

### Table: `inference_logs`

```sql
CREATE TABLE inference_logs (
    id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    correlation_id    VARCHAR(255) NOT NULL INDEX,
    provider          VARCHAR(100) NOT NULL,
    model             VARCHAR(200) NOT NULL,
    latency_ms        FLOAT NOT NULL,
    prompt_tokens     INTEGER DEFAULT 0,
    completion_tokens INTEGER DEFAULT 0,
    total_tokens      INTEGER DEFAULT 0,
    request_preview   TEXT DEFAULT '',
    response_preview  TEXT DEFAULT '',
    status            VARCHAR(20) NOT NULL,
    error_message     TEXT,
    extra_data        TEXT,  -- JSON string
    created_at        TIMESTAMP NOT NULL DEFAULT now()
);

CREATE INDEX idx_inference_logs_correlation_id ON inference_logs(correlation_id);
```

### Entity Relationships

```
Conversation (1) ────── (N) Message
    │
    │  (identified by session_id, no FK)
    │
InferenceLog (standalone, linked by correlation_id string)
```

---

## 6. API Contract

### Health

| Method | Path | Request | Response | Status |
|--------|------|---------|----------|--------|
| GET | `/health` | — | `ApiResponse(data={status: "ok"})` | 200 |

### Conversations

| Method | Path | Request | Response | Status |
|--------|------|---------|----------|--------|
| POST | `/conversations` | `{title?: string}` + Header `X-Session-ID` | `ApiResponse(data=ConversationResponse)` | 201 |
| GET | `/conversations` | Query: `limit?`, `offset?` + Header `X-Session-ID` | `ApiResponse(data=ConversationListItem[])` | 200 |
| DELETE | `/conversations/{conv_id}` | — | `ApiResponse(success=true)` | 200 |

### Messages

| Method | Path | Request | Response | Status |
|--------|------|---------|----------|--------|
| GET | `/conversations/{conv_id}/messages` | Query: `limit?`, `offset?` | `ApiResponse(data=MessageResponse[])` | 200 |

### WebSocket

| Path | Query | Flow |
|------|-------|------|
| `WS /ws/chat/{conv_id}` | `session_id` | Client sends text, server streams tokens |

### Ingestion

| Method | Path | Request | Response | Status |
|--------|------|---------|----------|--------|
| POST | `/logs` | `LogRequest` (correlation_id, provider, model, latency, tokens, status) | `ApiResponse(data={id: uuid})` | 200 |
| GET | `/logs` | Query: `correlation_id?` | `ApiResponse(data=LogEntry[])` | 200 |

### Metrics

| Method | Path | Request | Response | Status |
|--------|------|---------|----------|--------|
| GET | `/metrics` | Query: `hours` (1-8760), `bucket` (hour/minute) | `ApiResponse(data=MetricsResponse)` | 200 |

---

## 7. Frontend Component Tree

```
<BrowserRouter>                         (main.jsx)
  └── <App>                             (App.jsx)
        ├── <Sidebar>                    (inline in App.jsx)
        │     └── <NavLink> × 2          (Chat + Dashboard icons)
        │
        └── <Routes>                     (React Router)
              ├── Route "/" ──> <Chat>
              ├── Route "/chat" ──> <Chat>
              ├── Route "/chat/:convId" ──> <Chat>
              └── Route "/dashboard" ──> <Dashboard>

<Chat>                                   (Chat.jsx)
├── <Sidebar>                            (Conversation list)
│     ├── "New Chat" button
│     └── Conversation items (sorted by last_activity)
│           └── Delete button
│
├── Status bar ("Connected" / "Connecting...")
│
├── Message list (scrollable)
│     ├── <WelcomeScreen>                (shown when no messages)
│     │     └── Suggestion buttons × 4
│     └── <MessageBubble> × N
│           ├── User message (right-aligned, plain text)
│           └── Assistant message (left-aligned, markdown)
│                 └── <Markdown>
│                       └── <ReactMarkdown> + GFM
│
├── Input area
│     └── <AutoTextarea> + Send button
│
└── Custom Hooks:
      ├── useConversations()             (REST CRUD, auto-refresh)
      └── useChat(conversationId)       (WebSocket, message buffer, streaming state)

<Dashboard>                              (Dashboard.jsx)
├── Header + Time range selector (1h/6h/24h/72h)
├── Summary cards (4×4 grid)
│     ├── Total Requests, Throughput
│     ├── Success Rate, Error Rate
│     ├── Avg Latency, Max Latency
│     ├── Latency/Token, Avg Tokens
│     └── Total Tokens, Error Count, Range
├── Charts (3-column grid)
│     ├── <MiniBar> (Requests over time)
│     ├── <MiniBar> (Errors over time)
│     └── <Sparkline> (Avg Latency over time)
├── Models table
│     └── Model / Requests / Errors / Avg Latency / Total Tokens / ms per token
└── Back to Chat link
```

---

## 8. Deployment Architecture

### Docker Compose (Development)

```
┌─────────────────────────────────────────────────────────┐
│  docker-compose.yml                                      │
│                                                          │
│  ┌──────────────┐    ┌──────────────┐   ┌────────────┐  │
│  │  postgres:16  │    │  backend     │   │  frontend  │  │
│  │  :5432        │◄───│  :8000       │──►│  :8080     │  │
│  │  POSTGRES_DB= │    │  uvicorn     │   │  nginx     │  │
│  │  ollive       │    │  app.main:app│   │  proxies → │  │
│  └──────────────┘    └──────────────┘   │  /api, /ws  │  │
│                                          └────────────┘  │
└─────────────────────────────────────────────────────────┘
```

### Kubernetes (Production)

```
┌──────────────────────────────────────────────────────────────────┐
│  Namespace: ollive                                               │
│                                                                  │
│  ┌──────────────┐    ┌──────────────┐    ┌───────────────────┐  │
│  │  Ingress      │───►│  Frontend    │    │  Backend          │  │
│  │  ollive.local │    │  Service:80  │───►│  Service:8000     │  │
│  │  nginx        │    │  Pods: 2     │    │  Pods: 2          │  │
│  └──────────────┘    │  nginx:alpine │    │  Python 3.10      │  │
│                       └──────────────┘    │  Probes: /health  │  │
│                                            └────────┬─────────┘  │
│                                                     │            │
│                                            ┌────────▼─────────┐  │
│                                            │  PostgreSQL 16   │  │
│                                            │  StatefulSet     │  │
│                                            │  PVC: 10Gi       │  │
│                                            │  Replicas: 1     │  │
│                                            └──────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

**K8s Resources**:
- `k8s/namespace.yaml`
- `k8s/ingress.yaml` — nginx ingress, host: `ollive.local`
- `k8s/backend/configmap.yaml` — model, timeout, ingestion URL, log level
- `k8s/backend/secret.yaml` — `DATABASE_URL`, `OPENROUTER_API_KEY`
- `k8s/backend/deployment.yaml` — 2 replicas, resource limits, health checks
- `k8s/backend/service.yaml` — ClusterIP port 8000
- `k8s/frontend/configmap.yaml` — nginx config for proxy rules
- `k8s/frontend/deployment.yaml` — 2 replicas, nginx-based
- `k8s/frontend/service.yaml` — ClusterIP port 80
- `k8s/postgres/service.yaml` — Headless service
- `k8s/postgres/statefulset.yaml` — PostgreSQL 16, 10Gi PVC

---

## 9. Dependency Injection Wiring

All dependencies are wired in `backend/app/deps.py` using FastAPI's `Depends()`:

```
                    ┌─────────────────────┐
                    │  engine (singleton)  │
                    │  (db/database.py)    │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │  get_session()      │
                    │  (SQLModel Session) │
                    └──────────┬──────────┘
                               │
               ┌───────────────┼───────────────┐
               │               │               │
    ┌──────────▼──────────┐    │    ┌──────────▼──────────┐
    │ ChatRepository      │    │    │ IngestionRepository  │
    │ ConversationRepo    │    │    │ MetricsRepository    │
    └──────────┬──────────┘    │    └──────────┬──────────┘
               │               │               │
    ┌──────────▼──────────┐    │    ┌──────────▼──────────┐
    │ ChatService         │    │    │ IngestionService    │
    │ ConversationService │    │    │ MetricsService      │
    └──────────┬──────────┘    │    └──────────┬──────────┘
               │               │               │
               │    ┌──────────▼──────────┐    │
               │    │ LoggingClient       │    │
               │    │ (wraps LLM provider)│    │
               │    └─────────────────────┘    │
               │                               │
    ┌──────────▼───────────────────────────────▼──────────┐
    │                    FastAPI Routes                    │
    │  chat.py │ ingestion.py │ metrics.py │ health.py     │
    └─────────────────────────────────────────────────────┘
```

Key wiring in `deps.py`:

| Dependency | Scope | Creates |
|-----------|-------|---------|
| `get_session_id` | Request | Reads `X-Session-ID` header |
| `get_session` | Request | New `Session(engine)`, closed after request |
| `get_chat_repository` | Request | `ChatRepository(session)` |
| `get_llm_client` | Application | `LoggingClient(api_key, model, ingestion_url)` |
| `get_chat_service` | Request | `ChatService(repository, llm)` |
| `get_conversation_service` | Request | `ConversationService(repository)` |
| `get_ingestion_service` | Request | `IngestionService(repository)` |
| `get_metrics_service` | Request | `MetricsService(repository)` |

---

## 10. Security & Compliance

### PII Redaction

The `LoggingClient` calls `pii.redact()` on every message before it reaches the LLM provider. Patterns covered:

| Category | Pattern |
|----------|---------|
| Email | `[\w.+-]+@[\w-]+\.[\w.]+` |
| US Phone | `\d{3}[-.]?\d{3}[-.]?\d{4}` |
| SSN | `\d{3}-\d{2}-\d{4}` |
| Credit Card | `(?:\d[ -]*?){13,16}` |
| IP Address | `\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}` |
| Aadhaar | `[2-9]\d{3}\s?\d{4}\s?\d{4}` |
| PAN (India) | `[A-Z]{5}[0-9]{4}[A-Z]` |
| Passport (India) | `[A-Z]\d{7}` |
| Name Prefix | "my name is / I am / I'm / called" prefix |
| Address | Street/Road/Lane/Colony/Sector etc. |

### Session-Based Isolation

| Mechanism | Detail |
|-----------|--------|
| **Session ID** | `crypto.randomUUID()` in localStorage |
| **Scope** | Conversations isolated by `session_id` — users only see their own |
| **WebSocket guard** | `verify_ownership()` checks session match before streaming |
| **Auth** | None — basic isolation, not production security |

### API Key Protection

| Measure | Detail |
|---------|--------|
| **Source** | `OPENROUTER_API_KEY` env var (never hardcoded) |
| **Git** | `.env` in `.gitignore` + `.dockerignore` |
| **Production** | Kubernetes Secrets |

### Error Handling

| Error type | Response | Stack leak? |
|------------|----------|-------------|
| `AppException` | `{success: false, message, error_code}` | No |
| Generic exception | `{success: false, message: "Something went wrong"}` | No |
| LLM error (e.g., 402 credits) | User-friendly specific message | No |

---

## 11. Configuration Reference

### Backend Environment Variables (`backend/.env`)

| Variable | Default | Purpose |
|----------|---------|---------|
| `APP_NAME` | `Ollive AI` | Application name for logging |
| `DEBUG` | `false` | Enable debug mode (SQL echo, etc.) |
| `ENVIRONMENT` | `development` | Toggles JSON vs colored console logging |
| `LOG_LEVEL` | `INFO` | Logging level |
| `OPENROUTER_API_KEY` | `""` | API key for OpenRouter LLM access |
| `OPENROUTER_BASE_URL` | `https://openrouter.ai/api/v1` | OpenRouter API endpoint |
| `LLM_MODEL` | `openai/gpt-4o` | Default model for chat |
| `LLM_PROVIDER` | `openrouter` | Active provider from registry |
| `MAX_TOKENS` | `1024` | Max tokens per LLM response |
| `HTTP_TIMEOUT` | `5` | Timeout for HTTP calls (ingestion, LLM) |
| `DATABASE_URL` | `postgresql://postgres:postgres@localhost:5432/ollive` | PostgreSQL connection string |
| `INGESTION_URL` | `http://localhost:8000/logs` | Where LoggingClient POSTs inference data |

### Frontend Configuration

| Setting | Detail |
|---------|--------|
| **Vite dev proxy** | `/api` + `/ws` → `http://localhost:8000` |
| **Nginx prod proxy** | `/ws/`, `/api/`, `/logs`, `/metrics`, `/health` → backend |
| **SPA fallback** | All unmatched routes serve `index.html` |

---

## 12. Key Design Decisions

### Fire-and-Forget HTTP vs Queue-Based Ingestion (LLM Wrapper ↔ Ingestion)

The core tradeoff: how the `LoggingClient` (LLM wrapper) sends inference data to the ingestion pipeline.

**Current approach**: Fire-and-forget `POST /logs` via `httpx.AsyncClient` after the LLM stream completes. If the call fails, a warning is logged and data is silently dropped — the user's chat response is never affected.

```
LoggingClient (LLM wrapper)
  │  fire-and-forget POST /logs
  ▼
IngestionService → DB
  (silently dropped on failure)
```

**Alternative**: The LLM wrapper publishes to a queue, and a background consumer drains it and writes to the DB. Both in-memory and external brokers are viable.

```
LoggingClient (LLM wrapper)
  │  await queue.put(log_data)     ← non-blocking, always succeeds
  ▼
┌─ Queue Options ─────────────────────┐
│  asyncio.Queue  │  Redis Streams   │
│  (in-process)   │  RabbitMQ        │
│                 │  (external)      │
└─────────────────────────────────────┘
  │  background consumer drains
  ▼
IngestionService → DB
  (retry on failure, never drops)
```

| Aspect | Fire-and-forget HTTP (current) | Queue (asyncio.Queue) | Queue (Redis/RabbitMQ) |
|--------|-------------------------------|-----------------------|------------------------|
| **Data loss on failure** | Silent drop | Zero — consumer retries | Zero — persistent |
| **Latency to LLM path** | One HTTP POST (5s timeout) | `queue.put()` (~0.001ms) | `queue.put()` (~0.001ms) |
| **Durability** | N/A | In-memory — lost on restart | Persistent — survives crash |
| **Multi-process** | Works as-is | Not possible (per-process queue) | Shared across processes |
| **Operational complexity** | Minimal | Consumer lifecycle management | Requires running Redis/RabbitMQ |
| **Backpressure** | None | Queue size bounds producer | Configurable (maxlen, prefetch) |

**Why current was chosen**: Simplicity — no consumer, no broker, no state to manage. Acceptable for moderate throughput where occasional log drops are tolerable.

**When to revisit**: Add `asyncio.Queue` when data loss is unacceptable (compliance, billing). Move to Redis/RabbitMQ when multiple backend processes need a shared queue or when persistence across restarts is required.
