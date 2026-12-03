"""DOCLING_SERVE_ALLOWED_PRIVATE_IPS lets HTTP sources reach private addresses.

docling-core refuses HTTP sources on addresses that are not globally routable
unless they are in its ``allowed_private_ips``. The docling-serve setting adds
entries to that list at startup.
"""

import functools
import http.server
import logging
import threading

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from docling_core.utils.settings import settings as docling_core_settings

from docling_serve.private_ips import apply_allowed_private_ips
from docling_serve.settings import DoclingServeSettings, docling_serve_settings


@pytest.fixture(autouse=True)
def _empty_core_allowlist(monkeypatch):
    """Start every test from an empty docling-core allowlist, restored after."""
    monkeypatch.setattr(docling_core_settings, "allowed_private_ips", [])


# --- settings parsing ---------------------------------------------------------


def test_unset_by_default(monkeypatch):
    monkeypatch.delenv("DOCLING_SERVE_ALLOWED_PRIVATE_IPS", raising=False)
    assert DoclingServeSettings().allowed_private_ips is None


def test_parses_comma_separated(monkeypatch):
    monkeypatch.setenv("DOCLING_SERVE_ALLOWED_PRIVATE_IPS", "172.16.0.0/12, 10.0.0.5")
    assert DoclingServeSettings().allowed_private_ips == [
        "172.16.0.0/12",
        "10.0.0.5",
    ]


def test_parses_json_array(monkeypatch):
    monkeypatch.setenv(
        "DOCLING_SERVE_ALLOWED_PRIVATE_IPS", '["192.168.1.0/24", "fd00::/8"]'
    )
    assert DoclingServeSettings().allowed_private_ips == [
        "192.168.1.0/24",
        "fd00::/8",
    ]


@pytest.mark.parametrize("bad_entry", ["minio", "10.0.0.0/33", "300.1.2.3"])
def test_rejects_entry_that_is_not_an_ip_or_cidr(monkeypatch, bad_entry):
    monkeypatch.setenv("DOCLING_SERVE_ALLOWED_PRIVATE_IPS", f"10.0.0.0/8,{bad_entry}")
    with pytest.raises(ValidationError, match=bad_entry):
        DoclingServeSettings()


# --- applying to docling-core -------------------------------------------------


def test_none_leaves_core_allowlist_untouched():
    docling_core_settings.allowed_private_ips = ["10.0.0.5"]
    assert apply_allowed_private_ips(None) == ["10.0.0.5"]
    assert docling_core_settings.allowed_private_ips == ["10.0.0.5"]


def test_adds_to_core_allowlist_once():
    docling_core_settings.allowed_private_ips = ["10.0.0.5"]

    apply_allowed_private_ips(["172.16.0.0/12", "10.0.0.5"])
    apply_allowed_private_ips(["172.16.0.0/12", "10.0.0.5"])

    assert docling_core_settings.allowed_private_ips == ["10.0.0.5", "172.16.0.0/12"]


@pytest.mark.parametrize(
    ("entry", "kinds"),
    [
        ("127.0.0.1", "loopback"),
        ("::1", "loopback"),
        ("169.254.169.254", "link-local"),
        ("0.0.0.0/0", "loopback and link-local"),
    ],
)
def test_warns_about_sensitive_ranges(caplog, entry, kinds):
    with caplog.at_level(logging.WARNING, logger="docling_serve.private_ips"):
        apply_allowed_private_ips([entry])
    assert f"includes {kinds} addresses" in caplog.text


@pytest.mark.parametrize("entry", ["10.0.0.0/8", "172.16.0.0/12", "fd00::/8"])
def test_no_sensitive_warning_for_private_networks(caplog, entry):
    with caplog.at_level(logging.WARNING, logger="docling_serve.private_ips"):
        apply_allowed_private_ips([entry])
    assert "includes" not in caplog.text


# --- end to end ---------------------------------------------------------------


@pytest.fixture
def loopback_markdown_url(tmp_path):
    """A Markdown document served on 127.0.0.1, a non-public address."""
    (tmp_path / "doc.md").write_text("# Private document\n\nServed on loopback.\n")
    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler, directory=str(tmp_path)
    )
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}/doc.md"
    server.shutdown()
    thread.join()


@pytest.fixture
def fresh_orchestrator():
    """Give each app its own orchestrator: a cached one is bound to the event
    loop of the app that created it."""
    from docling_serve.orchestrator_factory import get_async_orchestrator

    get_async_orchestrator.cache_clear()
    yield
    get_async_orchestrator.cache_clear()


def _convert(url: str) -> dict:
    from docling_serve.app import create_app

    with TestClient(create_app()) as client:
        response = client.post(
            "/v1/convert/source",
            json={
                "sources": [{"kind": "http", "url": url}],
                "options": {"from_formats": ["md"], "to_formats": ["md"]},
            },
        )
    assert response.status_code == 200, response.text
    return response.json()


def test_private_source_is_refused_by_default(
    monkeypatch, loopback_markdown_url, fresh_orchestrator
):
    monkeypatch.setattr(docling_serve_settings, "allowed_private_ips", None)

    body = _convert(loopback_markdown_url)

    assert body["status"] == "failure"
    assert "URL is not allowed" in body["errors"][0]["error_message"]


def test_private_source_is_fetched_when_allowed(
    monkeypatch, loopback_markdown_url, fresh_orchestrator
):
    monkeypatch.setattr(docling_serve_settings, "allowed_private_ips", ["127.0.0.1"])

    body = _convert(loopback_markdown_url)

    assert body["status"] == "success", body["errors"]
    assert "Private document" in body["document"]["md_content"]
