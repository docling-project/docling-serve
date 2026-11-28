"""Tests for Redis Sentinel URL support in docling-serve settings."""

from docling_serve.settings import AsyncEngine, DoclingServeSettings


def test_sentinel_url_passes_settings_validation():
    settings = DoclingServeSettings(
        eng_kind=AsyncEngine.RQ,
        eng_rq_redis_url=(
            "redis+sentinel://host1:26379,host2:26379,host3:26379/mymaster"
        ),
    )
    assert settings.eng_rq_redis_url.startswith("redis+sentinel://")


def test_tls_sentinel_url_passes_settings_validation():
    settings = DoclingServeSettings(
        eng_kind=AsyncEngine.RQ,
        eng_rq_redis_url=(
            "rediss+sentinel://host1:26379,master?db=0"
            "&ssl_ca_certs=/etc/ca.pem&ssl_cert_reqs=required"
        ),
    )
    assert settings.eng_rq_redis_url.startswith("rediss+sentinel://")


def test_sentinel_url_missing_redis_url_still_fails():
    import pytest

    with pytest.raises(ValueError, match="RQ Redis url is required"):
        DoclingServeSettings(
            eng_kind=AsyncEngine.RQ,
            eng_rq_redis_url="",
        )


def test_rq_config_passes_sentinel_url_through(monkeypatch):
    from docling_serve import orchestrator_factory

    url = "rediss+sentinel://h1:26379,h2:26379/mymaster?db=0"
    monkeypatch.setattr(
        orchestrator_factory.docling_serve_settings,
        "eng_rq_redis_url",
        url,
    )

    config = orchestrator_factory._build_rq_config()

    assert config.redis_url == url


def test_rq_metrics_collector_builds_sentinel_client(monkeypatch):
    """The OTEL RQ metrics collector must handle redis+sentinel:// URLs.

    Regression: it used plain Redis.from_url(), which rejects Sentinel
    schemes and crashed the API at startup.
    """
    import redis.sentinel

    from docling_serve.rq_metrics_collector import get_redis_connection

    class FakeSentinelManager:
        def __init__(self, sentinels, sentinel_kwargs=None, **connection_kwargs):
            self.sentinels = sentinels
            self.sentinel_kwargs = sentinel_kwargs
            self.connection_kwargs = connection_kwargs

        def master_for(self, service_name, **kwargs):
            del kwargs
            return f"master-client:{service_name}"

    monkeypatch.setattr(redis.sentinel, "Sentinel", FakeSentinelManager)

    connection = get_redis_connection(
        "rediss+sentinel://h1:26379/h1?ssl_ca_certs=/ca.pem"
    )

    assert connection == "master-client:h1"


def test_otel_redis_url_logging_redacts_credentials():
    from docling_serve.otel_instrumentation import _redact_redis_url

    url = (
        "rediss+sentinel://:secret@h1:26379,h2:26379/myMaster"
        "?db=0&ssl_ca_certs=/tls/ca.pem"
    )
    redacted = _redact_redis_url(url)

    assert "secret" not in redacted
    assert redacted == (
        "rediss+sentinel://:***@h1:26379,h2:26379/myMaster"
        "?db=0&ssl_ca_certs=/tls/ca.pem"
    )
    # No-credential URLs pass through unchanged.
    assert _redact_redis_url("redis://host:6379/0") == "redis://host:6379/0"
