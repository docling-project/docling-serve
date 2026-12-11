"""Convert endpoints reject a request that names no output format jobkit exports."""

from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from docling_serve import app as app_module

SOURCES = [{"kind": "http", "url": "https://example.com/doc.pdf"}]
FILE = ("doc.md", b"# Title\n", "text/markdown")


@pytest.fixture
def client(monkeypatch) -> TestClient:
    monkeypatch.setattr(app_module, "get_async_orchestrator", lambda: MagicMock())
    with patch.object(app_module, "setup_otel_instrumentation"):
        return TestClient(app_module.create_app())


@pytest.mark.parametrize(
    ("path", "kwargs"),
    [
        (
            "/v1/convert/source",
            {"json": {"sources": SOURCES, "options": {"to_formats": ["yaml"]}}},
        ),
        (
            "/v1/convert/file",
            {"files": {"files": FILE}, "data": {"to_formats": "yaml"}},
        ),
        (
            "/v1/convert/file/async",
            {"files": {"files": FILE}, "data": {"to_formats": "yaml"}},
        ),
    ],
)
def test_convert_endpoints_reject_an_unsupported_format(client, path, kwargs):
    response = client.post(path, **kwargs)

    assert response.status_code == 422
    assert "to_formats" in response.json()["detail"]
