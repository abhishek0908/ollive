from sqlmodel import SQLModel


class MetricsSummaryResponse(SQLModel):
    range_hours: int
    total_requests: int
    error_count: int
    error_rate: float
    avg_latency_ms: float
    max_latency_ms: float
    p95_latency_ms: float
    avg_tokens: float
    total_tokens: int
    throughput_rph: float
    success_rate: float
    latency_per_token_ms: float


class TimelineEntry(SQLModel):
    time: str
    requests: int
    errors: int
    avg_latency_ms: float
    total_tokens: int


class ModelMetric(SQLModel):
    model: str
    requests: int
    errors: int
    avg_latency_ms: float
    total_tokens: int


class MetricsResponse(SQLModel):
    summary: MetricsSummaryResponse
    timeline: list[TimelineEntry]
    models: list[ModelMetric]


class LogEntry(SQLModel):
    id: str
    correlation_id: str
    model: str
    provider: str
    latency_ms: float
    tokens: dict
    status: str
    error: str | None = None
    created_at: str
