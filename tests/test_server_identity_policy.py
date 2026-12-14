"""Request coordinates must not use the identity of the server by default."""

from unittest.mock import patch

import pytest
from httpx import ASGITransport, AsyncClient

from docling_serve import app as app_module, orchestrator_factory
from docling_serve.orchestrator_factory import get_async_orchestrator

KEYS = {"access_key": "client-key", "secret_key": "client-secret"}
S3 = {"kind": "s3", "endpoint": "s3.example.com", "bucket": "server-artifacts"}
HTTP_SOURCE = {"kind": "http", "url": "https://example.com/a.pdf"}


class _ReachedOrchestrator(Exception):
    pass


class _Orchestrator:
    async def enqueue(self, **_kwargs):
        raise _ReachedOrchestrator


async def _post(monkeypatch, path: str, body: dict, *, allow: bool):
    monkeypatch.setattr(
        app_module.docling_serve_settings, "allow_server_identity_for_tasks", allow
    )
    with patch.object(app_module, "setup_otel_instrumentation"):
        app = app_module.create_app()
    app.dependency_overrides[get_async_orchestrator] = lambda: _Orchestrator()
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://app.io"
    ) as client:
        return await client.post(path, json=body)


REQUESTS = [
    pytest.param(
        "/v1/convert/source/batch",
        {"sources": [S3], "target": {**S3, **KEYS}},
        "source kind 's3'",
        id="batch-source",
    ),
    pytest.param(
        "/v1/convert/source/batch",
        {"sources": [{**S3, **KEYS}], "target": S3},
        "target kind 's3'",
        id="batch-target",
    ),
    pytest.param(
        "/v1/convert/source/batch",
        {"sources": [{**S3, **KEYS}], "targets": [{**S3, **KEYS}, S3]},
        "target kind 's3'",
        id="batch-second-target",
    ),
    pytest.param(
        "/v1/convert/source/batch",
        {
            "sources": [{"kind": "google_cloud_storage", "bucket": "b"}],
            "target": {**S3, **KEYS},
        },
        "source kind 'google_cloud_storage'",
        id="batch-gcs-source",
    ),
    pytest.param(
        "/v1/convert/source/async",
        {"sources": [HTTP_SOURCE], "target": S3},
        "target kind 's3'",
        id="convert-target",
    ),
]


@pytest.mark.asyncio
@pytest.mark.parametrize(("path", "body", "message"), REQUESTS)
async def test_request_with_server_identity_is_rejected(
    monkeypatch, path, body, message
):
    response = await _post(monkeypatch, path, body, allow=False)

    assert response.status_code == 422
    assert message in response.text
    assert "requires explicit credentials" in response.text


@pytest.mark.asyncio
@pytest.mark.parametrize(("path", "body", "message"), REQUESTS)
async def test_operator_can_opt_in(monkeypatch, path, body, message):
    with pytest.raises(_ReachedOrchestrator):
        await _post(monkeypatch, path, body, allow=True)


@pytest.mark.asyncio
async def test_request_with_own_credentials_is_accepted(monkeypatch):
    body = {"sources": [{**S3, **KEYS}], "target": {**S3, **KEYS}}
    with pytest.raises(_ReachedOrchestrator):
        await _post(monkeypatch, "/v1/convert/source/batch", body, allow=False)


@pytest.mark.parametrize("allow", [False, True])
def test_setting_reaches_the_worker_configs(monkeypatch, allow):
    settings = orchestrator_factory.docling_serve_settings
    monkeypatch.setattr(settings, "allow_server_identity_for_tasks", allow)

    assert (
        orchestrator_factory._build_cm_config().allow_server_identity_for_tasks is allow
    )
    assert (
        orchestrator_factory._build_rq_config().allow_server_identity_for_tasks is allow
    )
