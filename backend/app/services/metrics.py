from datetime import datetime, timedelta

from app.core.exceptions import AppException
from app.core.logger import get_logger
from app.repositories.metrics import MetricsRepository
from app.schemas.metrics import MetricsSummaryResponse, MetricsResponse, TimelineEntry, ModelMetric

logger = get_logger(__name__)


class MetricsService:
    def __init__(self, repository: MetricsRepository) -> None:
        self.repository = repository

    def summary(self, hours: int) -> MetricsSummaryResponse:
        if hours < 1 or hours > 8760:
            logger.warning("Invalid hours requested for summary", hours=hours)
            raise AppException("hours must be between 1 and 8760", status_code=400)

        since = datetime.utcnow() - timedelta(hours=hours)
        logger.debug("Computing metrics summary", hours=hours, since=since.isoformat())

        try:
            total = self.repository.count_total_since(since)
            errors = self.repository.count_errors_since(since)
            rows = self.repository.get_logs_since_desc(since)
        except Exception as e:
            logger.error("Failed to compute metrics summary", error=str(e))
            raise AppException(f"Failed to compute metrics summary: {str(e)}", status_code=500)

        latencies = [r.latency_ms for r in rows]
        tokens = [r.total_tokens for r in rows]
        success = [r for r in rows if r.status == "success"]

        avg_lat = round(sum(latencies) / len(latencies), 2) if latencies else 0
        avg_tok = round(sum(tokens) / len(tokens), 1) if tokens else 0
        result = MetricsSummaryResponse(
            range_hours=hours,
            total_requests=total,
            error_count=errors,
            error_rate=round(errors / total * 100, 2) if total else 0,
            avg_latency_ms=avg_lat,
            max_latency_ms=round(max(latencies), 2) if latencies else 0,
            p95_latency_ms=round(sorted(latencies)[int(len(latencies) * 0.95)], 2) if len(latencies) > 20 else (round(max(latencies), 2) if latencies else 0),
            avg_tokens=avg_tok,
            total_tokens=sum(tokens),
            throughput_rph=round(total / hours, 1) if hours else 0,
            success_rate=round(len(success) / total * 100, 2) if total else 0,
            latency_per_token_ms=round(avg_lat / avg_tok, 2) if avg_tok else 0,
        )
        logger.info("Metrics summary computed", total_requests=total, error_count=errors)
        return result

    def timeline(self, hours: int, bucket: str) -> list[TimelineEntry]:
        if hours < 1 or hours > 8760:
            logger.warning("Invalid hours requested for timeline", hours=hours)
            raise AppException("hours must be between 1 and 8760", status_code=400)

        since = datetime.utcnow() - timedelta(hours=hours)
        logger.debug("Computing metrics timeline", hours=hours, bucket=bucket)

        try:
            rows = self.repository.get_logs_since(since)
        except Exception as e:
            logger.error("Failed to compute metrics timeline", error=str(e))
            raise AppException(f"Failed to compute metrics timeline: {str(e)}", status_code=500)

        buckets: dict[str, dict] = {}
        for r in rows:
            if bucket == "hour":
                key = r.created_at.strftime("%Y-%m-%d %H:00")
            else:
                key = r.created_at.strftime("%Y-%m-%d %H:%M")

            b = buckets.setdefault(key, {"time": key, "requests": 0, "errors": 0, "latency_sum": 0.0, "latency_count": 0, "tokens": 0})
            b["requests"] += 1
            if r.status == "error":
                b["errors"] += 1
            b["latency_sum"] += r.latency_ms
            b["latency_count"] += 1
            b["tokens"] += r.total_tokens

        result = []
        for key in sorted(buckets):
            b = buckets[key]
            result.append(TimelineEntry(
                time=b["time"],
                requests=b["requests"],
                errors=b["errors"],
                avg_latency_ms=round(b["latency_sum"] / b["latency_count"], 2) if b["latency_count"] else 0,
                total_tokens=b["tokens"],
            ))

        logger.info("Metrics timeline computed", buckets=len(result))
        return result

    def models(self, hours: int) -> list[ModelMetric]:
        if hours < 1 or hours > 8760:
            logger.warning("Invalid hours requested for models", hours=hours)
            raise AppException("hours must be between 1 and 8760", status_code=400)

        since = datetime.utcnow() - timedelta(hours=hours)
        logger.debug("Computing model metrics", hours=hours)

        try:
            rows = self.repository.get_logs_since(since)
        except Exception as e:
            logger.error("Failed to compute model metrics", error=str(e))
            raise AppException(f"Failed to compute model metrics: {str(e)}", status_code=500)

        model_map: dict[str, dict] = {}
        for r in rows:
            m = model_map.setdefault(r.model, {"model": r.model, "requests": 0, "errors": 0, "latency_sum": 0.0, "latency_count": 0, "total_tokens": 0})
            m["requests"] += 1
            if r.status == "error":
                m["errors"] += 1
            m["latency_sum"] += r.latency_ms
            m["latency_count"] += 1
            m["total_tokens"] += r.total_tokens

        result = [
            ModelMetric(
                model=v["model"],
                requests=v["requests"],
                errors=v["errors"],
                avg_latency_ms=round(v["latency_sum"] / v["latency_count"], 2) if v["latency_count"] else 0,
                total_tokens=v["total_tokens"],
            )
            for v in model_map.values()
        ]
        logger.info("Model metrics computed", models=len(result))
        return result

    def get_all(self, hours: int, bucket: str = "hour") -> MetricsResponse:
        return MetricsResponse(
            summary=self.summary(hours),
            timeline=self.timeline(hours, bucket),
            models=self.models(hours),
        )
