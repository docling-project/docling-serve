"""OpenTelemetry instrumentation for docling-serve with metrics and traces."""

import logging

from opentelemetry import metrics, trace
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.exporter.prometheus import PrometheusMetricReader
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.trace.sampling import Decision, Sampler, SamplingResult
from opentelemetry.trace import SpanKind, TraceState, get_current_span
from opentelemetry.util.types import Attributes
from prometheus_client import REGISTRY, start_http_server

from docling_jobkit.redis_urls import create_sync_client

from docling_serve.ray_metrics_collector import RayCollector
from docling_serve.rq_metrics_collector import RQCollector

logger = logging.getLogger(__name__)


FILTERED_PATHS = {"/metrics", "/health", "/healthz", "/ready", "/readyz", "/livez"}


def _redact_redis_url(url: str) -> str:
    """Mask credentials before logging a Redis URL."""
    if "@" in url.split("://", 1)[-1]:
        scheme, rest = url.split("://", 1)
        userinfo, _, hostport = rest.rpartition("@")
        user = userinfo.partition(":")[0]
        return f"{scheme}://{user}:***@{hostport}"
    return url


def _parent_trace_state(parent_context) -> TraceState | None:
    """Return the tracestate of the parent span, or None if there is no valid parent."""
    span_context = get_current_span(parent_context).get_span_context()
    if not span_context.is_valid:
        return None
    return span_context.trace_state


class HealthMetricsFilterSampler(Sampler):
    """
    Sampler that filters out traces for health and metrics endpoints.

    Drops spans for /metrics, /health, /healthz, /readyz, /livez regardless
    of query parameters. All other endpoints are sampled normally (always on).

    The parent's tracestate is carried into the result, as the samplers in the
    SDK do, so that the W3C tracestate header survives this hop.
    """

    def should_sample(
        self,
        parent_context,
        trace_id: int,
        name: str,
        kind: SpanKind | None = None,
        attributes: Attributes | None = None,
        links=None,
        trace_state=None,
    ) -> SamplingResult:
        trace_state = _parent_trace_state(parent_context)

        if attributes:
            http_target = attributes.get("http.target") or attributes.get("url.path")
            if http_target:
                path = str(http_target).split("?")[0]
                if path in FILTERED_PATHS:
                    return SamplingResult(Decision.DROP, trace_state=trace_state)

        return SamplingResult(Decision.RECORD_AND_SAMPLE, trace_state=trace_state)

    def get_description(self) -> str:
        """Return description of the sampler."""
        return (
            "HealthMetricsFilterSampler: drops traces for health and metrics endpoints"
        )


def setup_otel_instrumentation(
    app,
    service_name: str = "docling-serve",
    enable_metrics: bool = True,
    enable_traces: bool = True,
    enable_prometheus: bool = True,
    enable_otlp_metrics: bool = False,
    redis_url: str | None = None,
    rq_queue_names: list[str] | None = None,
    metrics_port: int | None = None,
    ray_redis_manager=None,
    ray_metrics_refresh_interval: float = 30.0,
):
    """
    Set up OpenTelemetry instrumentation for FastAPI app.

    Args:
        app: FastAPI application instance
        service_name: Service name for OTEL resource
        enable_metrics: Enable OTEL metrics
        enable_traces: Enable OTEL traces
        enable_prometheus: Enable Prometheus metrics export
        enable_otlp_metrics: Enable OTLP metrics export (for OTEL collector)
        redis_url: Redis URL for RQ metrics (if using RQ engine)
        rq_queue_names: RQ queues to always report metrics for, even when empty
        metrics_port: If set, start a separate HTTP server on this port for /metrics
        ray_redis_manager: RedisStateManager instance for Ray metrics (if using Ray engine)
        ray_metrics_refresh_interval: Seconds between Ray tenant metrics refreshes
    """
    resource = Resource(attributes={SERVICE_NAME: service_name})

    # Setup traces
    if enable_traces:
        logger.info("Setting up OpenTelemetry traces with health/metrics filtering")
        sampler = HealthMetricsFilterSampler()
        trace_provider = TracerProvider(resource=resource, sampler=sampler)
        trace_provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
        trace.set_tracer_provider(trace_provider)

    # Setup metrics
    if enable_metrics:
        logger.info("Setting up OpenTelemetry metrics")
        metric_readers: list = []

        # Prometheus metrics reader (for scraping endpoint)
        if enable_prometheus:
            logger.info("Enabling Prometheus metrics export")
            prometheus_reader = PrometheusMetricReader()
            metric_readers.append(prometheus_reader)

        # OTLP metrics exporter (for OTEL collector)
        if enable_otlp_metrics:
            logger.info("Enabling OTLP metrics export")
            otlp_reader = PeriodicExportingMetricReader(OTLPMetricExporter())
            metric_readers.append(otlp_reader)

        if metric_readers:
            meter_provider = MeterProvider(
                resource=resource,
                metric_readers=metric_readers,
            )
            metrics.set_meter_provider(meter_provider)

        if metrics_port:
            try:
                start_http_server(metrics_port)
                logger.info(f"Serving metrics on port {metrics_port}")
            except OSError as e:
                raise RuntimeError(
                    f"Failed to start metrics server on port {metrics_port}: {e}"
                ) from e

    # Instrument FastAPI - use excluded_urls to suppress both traces AND metrics
    # for health/readiness/metrics endpoints. The custom sampler above only filters
    # trace spans
    # Patterns are anchored with $ to avoid matching substrings like /healthcheck.
    excluded_urls = ",".join(f"{p}$" for p in FILTERED_PATHS)
    logger.info(
        "Instrumenting FastAPI with OpenTelemetry (excluded_urls=%s)",
        excluded_urls,
    )
    FastAPIInstrumentor.instrument_app(app, excluded_urls=excluded_urls)

    # Register RQ metrics if Redis URL is provided
    if redis_url and enable_prometheus:
        logger.info(
            f"Registering RQ metrics collector for Redis at "
            f"{_redact_redis_url(redis_url)}"
        )
        # Sentinel-aware client factory (handles redis+sentinel:// URLs).
        connection = create_sync_client(redis_url)
        REGISTRY.register(RQCollector(connection, queue_names=rq_queue_names or []))

    # Register Ray metrics if RedisStateManager is provided
    if ray_redis_manager and enable_prometheus:
        logger.info("Registering Ray metrics collector")
        REGISTRY.register(
            RayCollector(
                ray_redis_manager, refresh_interval=ray_metrics_refresh_interval
            )
        )


def get_metrics_endpoint_content():
    """
    Get Prometheus metrics content for /metrics endpoint.

    Returns:
        Prometheus-formatted metrics content
    """
    from prometheus_client import REGISTRY, generate_latest

    return generate_latest(REGISTRY)
